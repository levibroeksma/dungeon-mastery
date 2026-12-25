"""Metadata boundaries only; no network, Cargo or candidate artifacts in discovery."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from email.message import Message
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cargo_sparse_metadata import (
    SparseRejected, index_endpoint, read_index, correlate_candidate, fetch_candidate,
    read_document, MAX_INDEX_BYTES,
    filter_recent_index,
)

NOW = datetime(2026, 12, 20, 12, tzinfo=timezone.utc)
CHECKSUM = 'a' * 64


def documents():
    index = {'name': 'worker', 'vers': '0.9.0', 'cksum': CHECKSUM, 'yanked': False,
             'features': {'default': ['http'], 'http': ['dep:optional']},
             'features2': {'extra': ['renamed?/feature']}, 'v': 2,
             'deps': [], 'rust_version': '1.91', 'links': None}
    api = {'version': {'id': 7, 'crate': 'worker', 'num': '0.9.0', 'checksum': CHECKSUM,
                      'yanked': False, 'created_at': '2026-12-18T12:00:00Z',
                      'features': {'http': ['dep:optional'], 'default': ['http'],
                                   'extra': ['renamed?/feature']}}}
    deps = {'dependencies': []}
    for i, (kind, optional, target) in enumerate((('normal', True, None),
            ('dev', False, 'cfg(windows)'), ('build', False, None)), 1):
        name = 'dep' + str(i)
        index['deps'].append({'name': name, 'req': '^1.2', 'kind': kind,
            'optional': optional, 'default_features': False, 'features': ['two', 'one'],
            'target': target, 'registry': None})
        deps['dependencies'].append({'id': i, 'version_id': 7, 'crate_id': name,
            'req': '^1.2', 'kind': kind, 'optional': optional, 'default_features': False,
            'features': ['one', 'two'], 'target': target, 'downloads': 0})
    index['deps'][0].update(name='renamed', package='dep1')
    deps['dependencies'][0]['explicit_name_in_toml'] = 'renamed'
    return index, api, deps


def ndjson(row):
    return (json.dumps(row) + '\n').encode()


class MetadataTests(unittest.TestCase):
    def test_recent_index_hints_prune_only_known_young_rows_and_never_admit(self):
        original, api, deps = documents()
        values = [(NOW - timedelta(hours=49)).isoformat(), (NOW - timedelta(hours=48)).isoformat(),
                  (NOW - timedelta(hours=1)).isoformat(), None, 'invalid',
                  (NOW + timedelta(hours=1)).isoformat()]
        rows = []
        for i, value in enumerate(values):
            row = dict(original, vers='0.9.' + str(i))
            if value is not None: row['pubtime'] = value
            rows.append(row)
        body = b''.join(ndjson(row) for row in rows)
        served, excluded = filter_recent_index(body, 'worker', NOW)
        self.assertEqual(served, b''.join(ndjson(row) for i, row in enumerate(rows) if i != 2))
        self.assertEqual([item['version'] for item in excluded], ['0.9.2'])
        row = dict(original, pubtime=(NOW - timedelta(days=10)).isoformat())
        served, excluded = filter_recent_index(ndjson(row), 'worker', NOW)
        self.assertEqual(excluded, [])
        api['version']['created_at'] = (NOW - timedelta(hours=1)).isoformat()
        with self.assertRaises(SparseRejected):
            correlate_candidate('worker', '0.9.0', served, api, deps, NOW)

    def test_api_omitted_alias_is_preserved_as_index_only_and_ambiguity_blocks(self):
        row, api, deps = documents()
        deps['dependencies'][0].pop('explicit_name_in_toml')
        report = correlate_candidate('worker', '0.9.0', ndjson(row), api, deps, NOW)
        self.assertEqual(report['dependencies'][0]['alias'], 'renamed')
        self.assertFalse(report['dependencies'][0]['alias_api_confirmed'])
        row, api, deps = documents()
        confirmed = correlate_candidate('worker', '0.9.0', ndjson(row), api, deps, NOW)
        self.assertTrue(confirmed['dependencies'][0]['alias_api_confirmed'])
        duplicate = deepcopy(row['deps'][0]); duplicate['name'] = 'another-alias'; row['deps'].append(duplicate)
        api_row = deepcopy(deps['dependencies'][0]); api_row.pop('explicit_name_in_toml'); api_row['id'] = 99
        deps['dependencies'][0].pop('explicit_name_in_toml'); deps['dependencies'].append(api_row)
        with self.assertRaises(SparseRejected):
            correlate_candidate('worker', '0.9.0', ndjson(row), api, deps, NOW)

    def test_large_web_sys_metadata_has_a_scoped_profile_only(self):
        row, api, deps = documents()
        features = {'feature-' + str(i): [] for i in range(600)}
        row['features'] = features; row.pop('features2'); row.pop('v')
        api['version']['features'] = features
        with self.assertRaises(SparseRejected):
            correlate_candidate('worker', '0.9.0', ndjson(row), api, deps, NOW)
        row['name'] = 'web-sys'; api['version']['crate'] = 'web-sys'
        self.assertEqual(len(correlate_candidate('web-sys', '0.9.0', ndjson(row), api, deps, NOW)['features']), 600)
        rows = [dict(row, vers='1.0.' + str(i), pubtime='x' * 48000) for i in range(90)]
        body = b''.join(ndjson(r) for r in rows)
        self.assertGreater(len(body), 4 * 1024 * 1024)
        self.assertLess(len(body), 8 * 1024 * 1024)
        self.assertEqual(len(read_index(body, 'web-sys')), 90)
        class Response:
            status = 200
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def geturl(self): return selected_url
            def read(self, size): return body[:size]
        for package, accepted in (('web-sys', True), ('worker', False)):
            selected_url = index_endpoint(package)
            response = Response(); response.headers = Message()
            response.headers['Content-Type'] = 'text/plain'
            response.headers['Content-Length'] = str(len(body))
            with patch('cargo_sparse_metadata.build_opener') as opener:
                opener.return_value.open.return_value = response
                if accepted: self.assertEqual(read_document(selected_url), body)
                else:
                    with self.assertRaises(SparseRejected): read_document(selected_url)

    def test_names_and_all_canonical_sparse_path_lengths(self):
        for name, suffix in [('a', '1/a'), ('ab', '2/ab'), ('abc', '3/a/abc'),
                             ('worker', 'wo/rk/worker'), ('serde_json', 'se/rd/serde_json')]:
            self.assertEqual(index_endpoint(name), 'https://index.crates.io/' + suffix)
        for name in ('../worker', 'Worker', 'https://outside.invalid', '', 'x' * 65):
            with self.subTest(name=name), patch('cargo_sparse_metadata.build_opener') as net:
                with self.assertRaises(SparseRejected): fetch_candidate(name, '0.9.0')
                net.assert_not_called()
        with patch('cargo_sparse_metadata.build_opener') as net:
            with self.assertRaises(SparseRejected): fetch_candidate('worker', '^0.9')
            net.assert_not_called()

    def test_index_strict_identity_duplicates_and_bounds(self):
        row, _, _ = documents(); body = ndjson(row)
        self.assertEqual(read_index(body, 'worker')['0.9.0'], row)
        bad = deepcopy(row); bad['name'] = 'other'
        for value in (b'', b'not-json\n', body + body, ndjson(bad), b'x' * (MAX_INDEX_BYTES + 1),
                      b'{"name":"worker","name":"worker","vers":"0.9.0"}\n'):
            with self.subTest(value=value[:40]), self.assertRaises(SparseRejected):
                read_index(value, 'worker')

    def test_ranges_v2_features_all_dependency_roles_targets_and_aliases_are_data(self):
        row, api, deps = documents()
        report = correlate_candidate('worker', '0.9.0', ndjson(row), api, deps, NOW)
        self.assertEqual(report['checksum'], CHECKSUM)
        self.assertEqual(report['features'], api['version']['features'])
        self.assertEqual({d['kind'] for d in report['dependencies']}, {'normal', 'dev', 'build'})
        self.assertEqual(report['dependencies'][0]['requirement'], '^1.2')
        self.assertEqual(report['dependencies'][0]['package'], 'dep1')
        self.assertEqual(report['index_sha256'], hashlib.sha256(ndjson(row)).hexdigest())

    def test_every_correlated_identity_checksum_feature_and_declaration_drift_blocks(self):
        for field in ('name', 'version', 'checksum', 'yanked', 'features', 'version-id',
                      'missing-dep', 'requirement', 'kind', 'optional', 'target', 'alias',
                      'foreign-registry', 'unknown-schema', 'duplicate-feature', 'duplicate-dep'):
            row, api, deps = documents()
            if field == 'name': api['version']['crate'] = 'other'
            if field == 'version': api['version']['num'] = '0.9.1'
            if field == 'checksum': api['version']['checksum'] = 'b' * 64
            if field == 'yanked': row['yanked'] = True
            if field == 'features': api['version']['features']['http'] = []
            if field == 'version-id': deps['dependencies'][0]['version_id'] = 8
            if field == 'missing-dep': deps['dependencies'].pop()
            if field == 'requirement': deps['dependencies'][0]['req'] = '^2'
            if field == 'kind': deps['dependencies'][0]['kind'] = 'dev'
            if field == 'optional': deps['dependencies'][0]['optional'] = False
            if field == 'target': deps['dependencies'][0]['target'] = 'cfg(unix)'
            if field == 'alias': deps['dependencies'][0]['explicit_name_in_toml'] = 'wrong-alias'
            if field == 'foreign-registry': row['deps'][0]['registry'] = 'https://outside.invalid/index'
            if field == 'unknown-schema': row['deps'][0]['artifact'] = ['bin']
            if field == 'duplicate-feature': row['features2']['http'] = []
            if field == 'duplicate-dep': row['deps'].append(deepcopy(row['deps'][0]))
            with self.subTest(field=field), self.assertRaises(SparseRejected):
                correlate_candidate('worker', '0.9.0', ndjson(row), api, deps, NOW)

    def test_publication_48h_boundary_future_missing_and_backwards_clock(self):
        row, api, deps = documents()
        for value in ((NOW - timedelta(hours=47, minutes=59)).isoformat(),
                      (NOW + timedelta(seconds=1)).isoformat(), None):
            api['version']['created_at'] = value
            with self.assertRaises(SparseRejected):
                correlate_candidate('worker', '0.9.0', ndjson(row), api, deps, NOW)
        api['version']['created_at'] = (NOW - timedelta(hours=48)).isoformat()
        correlate_candidate('worker', '0.9.0', ndjson(row), api, deps, NOW)
        with patch('cargo_sparse_metadata._now', side_effect=[NOW, NOW - timedelta(seconds=1)]), \
             patch('cargo_sparse_metadata.read_document', side_effect=[ndjson(row), json.dumps(api).encode(), json.dumps(deps).encode()]):
            with self.assertRaises(SparseRejected): fetch_candidate('worker', '0.9.0')

    def test_transport_rejects_redirect_encoding_headers_type_lengths_and_oversize(self):
        url = index_endpoint('worker'); good = b'{}\n'
        for mutation in ('url', 'status', 'encoding', 'duplicate', 'link', 'type', 'missing-type', 'length', 'oversize'):
            headers = Message(); headers['Content-Type'] = 'text/plain'; body = good
            status = 200; actual_url = url
            if mutation == 'url': actual_url = 'https://outside.invalid'
            if mutation == 'status': status = 302
            if mutation == 'encoding': headers['Content-Encoding'] = 'gzip'
            if mutation == 'duplicate': headers['Content-Type'] = 'text/plain'
            if mutation == 'link': headers['Link'] = '<next>; rel="next"'
            if mutation == 'type': headers.replace_header('Content-Type', 'text/html')
            if mutation == 'missing-type': del headers['Content-Type']
            if mutation == 'length': headers['Content-Length'] = '99'
            if mutation == 'oversize': body = b'x' * (MAX_INDEX_BYTES + 1)
            class Response:
                def __enter__(self): return self
                def __exit__(self, *args): pass
                def geturl(self): return actual_url
                def read(self, size): return body[:size]
            response = Response(); response.headers = headers; response.status = status
            with self.subTest(mutation=mutation), patch('cargo_sparse_metadata.build_opener') as opener:
                opener.return_value.open.return_value = response
                with self.assertRaises(SparseRejected): read_document(url)

    def test_success_reads_only_three_fixed_metadata_endpoints_and_never_artifacts(self):
        row, api, deps = documents()
        with patch('cargo_sparse_metadata._now', return_value=NOW), \
             patch('cargo_sparse_metadata.read_document', side_effect=[ndjson(row), json.dumps(api).encode(), json.dumps(deps).encode()]) as read:
            report = fetch_candidate('worker', '0.9.0')
        self.assertEqual([c.args[0] for c in read.call_args_list], [index_endpoint('worker'),
            'https://crates.io/api/v1/crates/worker/0.9.0',
            'https://crates.io/api/v1/crates/worker/0.9.0/dependencies'])
        self.assertEqual(report['profile'], 'read-only-cargo-index-api-candidate-not-install-approval')

    def test_transport_positive_and_archive_or_foreign_source_bypasses(self):
        for url, media in ((index_endpoint('worker'), 'text/plain'),
                ('https://crates.io/api/v1/crates/worker/0.9.0', 'application/json'),
                ('https://crates.io/api/v1/crates/worker/0.9.0/dependencies', 'application/json')):
            class Response:
                status = 200
                def __enter__(self): return self
                def __exit__(self, *args): pass
                def geturl(self): return url
                def read(self, size): return b'{}\n'
            response = Response(); response.headers = Message()
            response.headers['Content-Type'] = media + '; charset=utf-8'
            response.headers['Content-Length'] = '3'
            with self.subTest(url=url), patch('cargo_sparse_metadata.build_opener') as opener:
                opener.return_value.open.return_value = response
                self.assertEqual(read_document(url), b'{}\n')
        for url in ('https://crates.io/api/v1/crates/worker/0.9.0/download',
                    'https://static.crates.io/crates/worker/worker-0.9.0.crate',
                    'https://outside.invalid/wo/rk/worker', 'file:///index/worker',
                    index_endpoint('worker') + '?next=1',
                    'https://index.crates.io/anything/worker'):
            with self.subTest(url=url), patch('cargo_sparse_metadata.build_opener') as opener:
                with self.assertRaises(SparseRejected): read_document(url)
                opener.assert_not_called()


if __name__ == '__main__':
    unittest.main(verbosity=2)
