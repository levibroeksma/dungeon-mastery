"""Candidate graph boundaries; discovery never starts Cargo or fetches providers."""
from copy import deepcopy
from contextlib import redirect_stdout, nullcontext
from datetime import datetime, timedelta, timezone
import http.client
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cargo_candidate_graph import GraphRejected, MetadataGateway, parse_lock, observe, TOOL_HASHES
from cargo_sparse_metadata import SparseRejected
from cargo_metadata_fixture import FixtureRejected

ROOT = 'dm-worker-metadata-candidate'
SOURCE = 'registry+https://github.com/rust-lang/crates.io-index'
LEAF = 'metadata-fixture-leaf'


def entries():
    rows = [{'name': ROOT, 'version': '0.0.0', 'dependencies': ['worker', 'worker-macros']}]
    for name, version, checksum, dependencies in (
            ('worker', '0.9.0', 'a' * 64, [LEAF + ' 1.0.0']),
            ('worker-macros', '0.9.0', 'b' * 64, [LEAF + ' 2.0.0']),
            (LEAF, '1.0.0', 'c' * 64, []), (LEAF, '2.0.0', 'd' * 64, [])):
        row = {'name': name, 'version': version, 'source': SOURCE, 'checksum': checksum}
        if dependencies: row['dependencies'] = dependencies
        rows.append(row)
    return rows


def lock(rows=None):
    lines = ['version = 3']
    for row in entries() if rows is None else rows:
        lines.append('[[package]]')
        for key, value in row.items():
            lines.append(key + '=' + json.dumps(value))
    return ('\n'.join(lines) + '\n').encode()


def index(name='worker'):
    row = {'name': name, 'vers': '0.9.0', 'deps': [], 'features': {},
           'cksum': 'a' * 64, 'yanked': False}
    return (json.dumps(row) + '\n').encode()


def request(gateway, path, *, method='GET', headers=(), host='default'):
    connection = http.client.HTTPConnection('127.0.0.1', gateway.port, timeout=3)
    try:
        connection.putrequest(method, path, skip_host=True)
        if host is not None:
            connection.putheader('Host', f'127.0.0.1:{gateway.port}' if host == 'default' else host)
        for key, value in headers: connection.putheader(key, value)
        connection.endheaders()
        response = connection.getresponse()
        return response.status, response.read()
    finally:
        connection.close()


class LockTests(unittest.TestCase):
    def test_invalid_lock_is_rejected(self):
        with self.assertRaises(GraphRejected):
            parse_lock(b'not toml')

    def test_exact_root_and_unambiguous_multiple_version_edges(self):
        report = parse_lock(lock())
        identities = [(row['package'], row['version']) for row in report]
        self.assertEqual(identities, sorted(identities))
        self.assertEqual(set(identities), {(ROOT, '0.0.0'), ('worker', '0.9.0'),
            ('worker-macros', '0.9.0'), (LEAF, '1.0.0'), (LEAF, '2.0.0')})
        by_id = {(row['package'], row['version']): row for row in report}
        self.assertIsNone(by_id[(ROOT, '0.0.0')]['checksum'])
        self.assertEqual(by_id[('worker', '0.9.0')]['checksum'], 'a' * 64)
        self.assertEqual(by_id[('worker', '0.9.0')]['dependencies'],
                         [{'package': LEAF, 'version': '1.0.0'}])
        self.assertEqual(by_id[('worker-macros', '0.9.0')]['dependencies'],
                         [{'package': LEAF, 'version': '2.0.0'}])
        self.assertEqual(by_id[(ROOT, '0.0.0')]['dependencies'],
                         [{'package': 'worker', 'version': '0.9.0'},
                          {'package': 'worker-macros', 'version': '0.9.0'}])

    def test_root_identity_pins_sources_checksums_references_and_orphans_reject(self):
        for mutation in ('root-name', 'root-version', 'root-dependency', 'root-source',
                         'pin', 'foreign-source', 'missing-source', 'checksum',
                         'duplicate-package', 'duplicate-edge', 'ambiguous-edge',
                         'missing-edge', 'orphan', 'unexpected-field'):
            rows = entries()
            if mutation == 'root-name': rows[0]['name'] = 'other-root'
            if mutation == 'root-version': rows[0]['version'] = '1.0.0'
            if mutation == 'root-dependency': rows[0]['dependencies'].append(LEAF + ' 1.0.0')
            if mutation == 'root-source': rows[0]['source'] = SOURCE
            if mutation == 'pin': rows[1]['version'] = '0.9.1'
            if mutation == 'foreign-source': rows[1]['source'] = 'registry+https://outside.invalid/index'
            if mutation == 'missing-source': rows[1].pop('source')
            if mutation == 'checksum': rows[1]['checksum'] = 'not-a-sha256'
            if mutation == 'duplicate-package': rows.append(deepcopy(rows[-1]))
            if mutation == 'duplicate-edge': rows[1]['dependencies'] *= 2
            if mutation == 'ambiguous-edge': rows[1]['dependencies'] = [LEAF]
            if mutation == 'missing-edge': rows[1]['dependencies'] = ['not-in-this-lock']
            if mutation == 'orphan': rows.append({'name': 'unused', 'version': '1.0.0',
                                                 'source': SOURCE, 'checksum': 'e' * 64})
            if mutation == 'unexpected-field': rows[1]['replace'] = 'other'
            with self.subTest(mutation=mutation), patch('cargo_candidate_graph.read_document') as network:
                with self.assertRaises(GraphRejected): parse_lock(lock(rows))
                network.assert_not_called()

    def test_lock_format_and_size_are_bounded(self):
        body = lock()
        for value in (b'', b'\xff', body.replace(b'version = 3', b'version = 99'),
                      body + b'extra=true\n', b'x' * (1024 * 1024 + 1)):
            with self.subTest(value=value[:24]), self.assertRaises(GraphRejected): parse_lock(value)


def workspace_entries():
    rows = entries()
    rows[0] = {'name': 'dungeon-mastery-api', 'version': '0.0.0',
               'dependencies': ['dungeon-mastery-domain', 'worker', 'worker-macros']}
    rows.append({'name': 'dungeon-mastery-domain', 'version': '0.0.0'})
    return rows


class WorkspaceTests(unittest.TestCase):
    def test_fixed_candidate_manifests_match_the_explicit_two_member_scope(self):
        from cargo_candidate_graph import WORKSPACE_MANIFESTS
        self.assertEqual(WORKSPACE_MANIFESTS['crates/domain/Cargo.toml'],
                         (Path(__file__).resolve().parents[2] / 'crates/domain/Cargo.toml').read_bytes())
        documents = {n: tomllib.loads(b.decode()) for n, b in WORKSPACE_MANIFESTS.items()}
        self.assertEqual(documents['Cargo.toml'], {'workspace': {
            'members': ['apps/api', 'crates/domain'], 'resolver': '2'}})
        self.assertEqual(documents['crates/domain/Cargo.toml'], {'package': {
            'name': 'dungeon-mastery-domain', 'version': '0.0.0', 'edition': '2021'}})
        self.assertEqual(documents['apps/api/Cargo.toml'], {'package': {
            'name': 'dungeon-mastery-api', 'version': '0.0.0', 'edition': '2021'},
            'lib': {'crate-type': ['cdylib']}, 'dependencies': {
                'dungeon-mastery-domain': {'path': '../../crates/domain'},
                'worker': '=0.9.0', 'worker-macros': '=0.9.0'}})

    def test_fixed_workspace_has_two_local_members_and_preserves_registry_versions(self):
        graph = parse_lock(lock(workspace_entries()), workspace=True)
        local = [r for r in graph if r['checksum'] is None]
        self.assertEqual([r['package'] for r in local], ['dungeon-mastery-api', 'dungeon-mastery-domain'])
        self.assertEqual(local[1]['dependencies'], [])
        self.assertEqual(local[0]['dependencies'], [
            {'package': 'dungeon-mastery-domain', 'version': '0.0.0'},
            {'package': 'worker', 'version': '0.9.0'},
            {'package': 'worker-macros', 'version': '0.9.0'}])
        with self.assertRaises(GraphRejected): parse_lock(lock(workspace_entries()))
        with self.assertRaises(GraphRejected): parse_lock(lock(), workspace=True)

    def test_workspace_rejects_foreign_local_changes_and_provider_inversion(self):
        for mutation in ('core-edge', 'core-source', 'core-checksum', 'core-version',
                         'extra-local', 'api-source', 'api-checksum', 'missing-core',
                         'registry-core-edge', 'registry-api-edge', 'extra-api-edge'):
            rows = workspace_entries()
            if mutation == 'core-edge': rows[-1]['dependencies'] = ['worker']
            if mutation == 'core-source': rows[-1]['source'] = SOURCE
            if mutation == 'core-checksum': rows[-1]['checksum'] = 'f' * 64
            if mutation == 'core-version': rows[-1]['version'] = '0.0.1'
            if mutation == 'extra-local': rows.append({'name': 'other-local', 'version': '0.0.0'})
            if mutation == 'api-source': rows[0]['source'] = SOURCE
            if mutation == 'api-checksum': rows[0]['checksum'] = 'f' * 64
            if mutation == 'missing-core': rows.pop()
            if mutation == 'registry-core-edge': rows[1]['dependencies'].append('dungeon-mastery-domain')
            if mutation == 'registry-api-edge': rows[1]['dependencies'].append('dungeon-mastery-api')
            if mutation == 'extra-api-edge': rows[0]['dependencies'].append(LEAF + ' 1.0.0')
            with self.subTest(mutation=mutation), self.assertRaises(GraphRejected):
                parse_lock(lock(rows), workspace=True)

    def test_workspace_private_input_changes_block_and_local_members_never_get_api_reads(self):
        # Every simulated native outcome is deliberately rejected; no native proof.
        import cargo_candidate_graph as subject
        class IndexedGateway(MetadataGateway):
            def __enter__(self):
                super().__enter__()
                self.indexes['worker'] = index()
                return self
        for mutation, message in (('root-manifest', 'changed inputs'),
                ('core-manifest', 'changed inputs'), ('api-manifest', 'changed inputs'),
                ('marker', 'unexpected project output'), ('target', 'artifact/build output'),
                ('no-candidate-api', 'candidate metadata worker@0.9.0')):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                for name in ('cargo', 'rustc'):
                    path = root / name; path.write_bytes(b'\x7fELFsynthetic-' + name.encode()); path.chmod(0o700)
                def native(command, *, cwd, env, timeout, max_output_bytes):
                    self.assertEqual(command[1:3], ['generate-lockfile', '--manifest-path'])
                    self.assertEqual(Path(command[3]), cwd / 'Cargo.toml')
                    self.assertEqual((cwd / 'crates/domain/Cargo.toml').read_bytes(),
                                     (Path(__file__).resolve().parents[2] / 'crates/domain/Cargo.toml').read_bytes())
                    self.assertEqual(set(subject.WORKSPACE_MANIFESTS),
                                     {'Cargo.toml', 'apps/api/Cargo.toml', 'crates/domain/Cargo.toml'})
                    rows = workspace_entries()[:3] + [workspace_entries()[-1]]
                    for row in rows[1:3]: row.pop('dependencies', None)
                    (cwd / 'Cargo.lock').write_bytes(lock(rows))
                    if mutation.endswith('-manifest'):
                        path = {'root-manifest': 'Cargo.toml', 'core-manifest': 'crates/domain/Cargo.toml',
                                'api-manifest': 'apps/api/Cargo.toml'}[mutation]
                        (cwd / path).write_bytes(b'changed')
                    if mutation == 'marker': (cwd / 'apps/api/EXECUTED').touch()
                    if mutation == 'target': Path(env['CARGO_TARGET_DIR']).mkdir()
                    return ''
                proof = {'tools': TOOL_HASHES, 'versions': {},
                    'profile': 'synthetic-cargo-generate-lockfile-age-filtered-only',
                    'leaf_version': '1.0.0', 'excluded_versions': ['1.1.0'], 'lock_sha256': 'f' * 64}
                capture = StringIO()
                with patch('cargo_candidate_graph._fingerprint', side_effect=lambda path: TOOL_HASHES[path.name]), \
                     patch('cargo_candidate_graph.qualify', return_value=proof), \
                     patch('cargo_candidate_graph.run_captured', side_effect=native), \
                     patch('cargo_candidate_graph.MetadataGateway', IndexedGateway), \
                     patch('cargo_candidate_graph.read_document', side_effect=SparseRejected('synthetic rejected API')) as provider, \
                     redirect_stdout(capture):
                    with self.assertRaisesRegex(GraphRejected, message):
                        observe(root / 'cargo', root / 'rustc', workspace=True)
                if mutation == 'no-candidate-api':
                    self.assertEqual(provider.call_args.args, ('https://crates.io/api/v1/crates/worker/0.9.0',))
                    summary = json.loads(capture.getvalue())
                    self.assertEqual(summary['profile'], 'observed-worker-workspace-lock-only-not-corroboration')
                    self.assertEqual(summary['registry_records'], 2)
                    self.assertEqual(summary['workspace_members'], ['apps/api', 'crates/domain'])
                    self.assertEqual(set(summary['manifest_hashes']), set(subject.WORKSPACE_MANIFESTS))
                    self.assertEqual(summary['manifest_sha256'], summary['manifest_hashes']['Cargo.toml'])
                else:
                    provider.assert_not_called()

    def test_unknown_profile_blocks_before_any_tools_or_sockets(self):
        for mode in (None, 0, 1, 'workspace', {}, []):
            with self.subTest(mode=mode), patch('subprocess.run') as process, patch('socket.socket') as sockets:
                with self.assertRaises(GraphRejected): parse_lock(lock(), workspace=mode)
                with self.assertRaises(GraphRejected): observe(Path('/missing/cargo'), Path('/missing/rustc'), workspace=mode)
                process.assert_not_called(); sockets.assert_not_called()


class GatewayTests(unittest.TestCase):
    def test_age_hints_filter_served_rows_but_keep_canonical_bytes_and_check_sources_first(self):
        now = datetime.now(timezone.utc)
        old = json.loads(index()); old['pubtime'] = (now - timedelta(hours=49)).isoformat()
        recent = dict(old, vers='0.9.1', pubtime=(now - timedelta(hours=1)).isoformat())
        old_bytes = (json.dumps(old) + '\n').encode()
        body = old_bytes + (json.dumps(recent) + '\n').encode()
        with patch('cargo_candidate_graph.read_document', return_value=body):
            with MetadataGateway() as gateway:
                self.assertEqual(request(gateway, '/index/wo/rk/worker'), (200, old_bytes))
                self.assertEqual(gateway.indexes['worker'], body)
                self.assertEqual([d['version'] for d in gateway.check()['pruned_index_versions']], ['0.9.1'])
        recent['deps'] = [{'name': 'other', 'req': '^1', 'registry': 'https://outside.invalid/index'}]
        body = old_bytes + (json.dumps(recent) + '\n').encode()
        with patch('cargo_candidate_graph.read_document', return_value=body):
            with MetadataGateway() as gateway:
                self.assertEqual(request(gateway, '/index/wo/rk/worker'), (403, b''))
                with self.assertRaises(GraphRejected): gateway.check()

    def test_first_failure_is_retained_after_a_later_valid_index(self):
        with patch('cargo_candidate_graph.read_document', side_effect=[b'not json', index('worker-macros')]):
            with MetadataGateway() as gateway:
                self.assertEqual(request(gateway, '/index/wo/rk/worker'), (403, b''))
                self.assertEqual(request(gateway, '/index/wo/rk/worker-macros')[0], 200)
                with self.assertRaisesRegex(GraphRejected, 'canonical index worker'):
                    gateway.check()

    def test_config_and_exact_canonical_index_route_serve_metadata_only(self):
        body = index()
        with patch('cargo_candidate_graph.read_document', return_value=body) as provider:
            with MetadataGateway() as gateway:
                status, response = request(gateway, '/index/config.json')
                self.assertEqual(status, 200)
                config = json.loads(response)
                self.assertTrue(config['dl'].startswith(gateway.origin + '/artifacts'))
                status, response = request(gateway, '/index/wo/rk/worker')
                self.assertEqual(status, 200); self.assertEqual(response, body)
                self.assertEqual(gateway.indexes['worker'], body)
                report = gateway.check()
                self.assertEqual(report['artifact_requests'], 0)
                self.assertGreaterEqual(report['requests'], 2)
            self.assertTrue(provider.called)
            self.assertTrue(all(call.args == ('https://index.crates.io/wo/rk/worker',)
                                for call in provider.call_args_list))

    def test_forbidden_requests_are_empty_and_poison_the_observation(self):
        cases = [('/artifacts/worker/0.9.0/download', 'GET', (), 'default'),
            ('/unknown', 'GET', (), 'default'),
            ('/index/not/the/worker', 'GET', (), 'default'),
            ('/index/wo/rk/worker?next=1', 'GET', (), 'default'),
            ('/index/wo/rk/worker#fragment', 'GET', (), 'default'),
            ('http://outside.invalid/index/config.json', 'GET', (), 'default'),
            ('http://[broken', 'GET', (), 'default'),
            ('/index/config.json', 'GET', (), 'outside.invalid'),
            ('/index/config.json', 'GET', (), None),
            ('outside.invalid:443', 'CONNECT', (), 'default'),
            ('/index/config.json', 'POST', (), 'default'),
            ('/index/config.json', 'FROB', (), 'default'),
            ('/index/config.json', 'GET', (('Content-Length', '1'),), 'default'),
            ('/index/config.json', 'GET', (('Transfer-Encoding', 'chunked'),), 'default'),
            ('/index/config.json', 'GET', (('Authorization', 'synthetic-only'),), 'default'),
            ('/index/config.json', 'GET', (('Proxy-Authorization', 'synthetic-only'),), 'default'),
            ('/index/config.json', 'GET', (('Authorization', ''),), 'default'),
            ('/index/config.json', 'GET', (('Authorization', ''), ('Authorization', 'synthetic-only')), 'default'),
            ('/index/config.json', 'GET', (('Proxy-Authorization', ''),), 'default'),
            ('/index/config.json', 'GET', (('Transfer-Encoding', ''),), 'default'),
            ('/index/config.json', 'GET', (('Content-Length', '0'), ('Content-Length', '1')), 'default'),
            ('/index/config.json', 'GET', (('X-Synthetic', 'x' * 9000),), 'default')]
        for path, method, headers, host in cases:
            with self.subTest(path=path, method=method, headers=headers[:1]), \
                 patch('cargo_candidate_graph.read_document') as provider:
                with MetadataGateway() as gateway:
                    status, body = request(gateway, path, method=method, headers=headers, host=host)
                    self.assertEqual(status, 403); self.assertEqual(body, b'')
                    with self.assertRaises(GraphRejected): gateway.check()
                provider.assert_not_called()

    def test_unknown_malformed_or_oversized_index_poison_without_serving_it(self):
        unsafe = []
        for mutation in ('foreign-registry', 'canonical-explicit-registry', 'git', 'path', 'artifact', 'future-schema'):
            row = json.loads(index())
            dep = {'name': 'other', 'req': '^1.0', 'features': [], 'optional': False,
                   'default_features': True, 'kind': 'normal', 'target': None}
            if mutation == 'foreign-registry': dep['registry'] = 'https://outside.invalid/index'
            if mutation == 'canonical-explicit-registry': dep['registry'] = 'https://github.com/rust-lang/crates.io-index'
            if mutation == 'git': dep['git'] = 'https://outside.invalid/repo'
            if mutation == 'path': dep['path'] = '/outside'
            if mutation == 'artifact': dep['artifact'] = ['bin']
            if mutation == 'future-schema': row['v'] = 3
            row['deps'] = [dep]; unsafe.append((json.dumps(row) + '\n').encode())
        for result in (b'not-json\n', index('other'), b'x' * (4 * 1024 * 1024 + 1), *unsafe):
            with self.subTest(result=result[:24]), patch('cargo_candidate_graph.read_document', return_value=result):
                with MetadataGateway() as gateway:
                    status, body = request(gateway, '/index/wo/rk/worker')
                    self.assertEqual((status, body), (403, b''))
                    with self.assertRaises(GraphRejected): gateway.check()
        with patch('cargo_candidate_graph.read_document', side_effect=SparseRejected('synthetic provider failure')):
            with MetadataGateway() as gateway:
                self.assertEqual(request(gateway, '/index/wo/rk/worker'), (403, b''))
                with self.assertRaises(GraphRejected): gateway.check()

    def test_request_budget_is_finite_even_for_inert_config_metadata(self):
        with patch('cargo_candidate_graph.read_document') as provider:
            with MetadataGateway() as gateway:
                for unused in range(384):
                    self.assertEqual(request(gateway, '/index/config.json')[0], 200)
                self.assertEqual(request(gateway, '/index/config.json'), (403, b''))
                with self.assertRaises(GraphRejected): gateway.check()
            provider.assert_not_called()


class NativeBoundaryTests(unittest.TestCase):
    def test_qualification_rejection_has_bounded_diagnostic_without_raw_error_text(self):
        cases = [('Native fixture command rejected: exit', 'native exit'),
                 ('Unexpected lock version, source, checksum or edges', 'lock mismatch'),
                 ('synthetic private payload must stay hidden', 'unsupported qualification')]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name in ('cargo', 'rustc'):
                path = root / name; path.write_bytes(b'\x7fELFsynthetic-' + name.encode()); path.chmod(0o700)
            for reason, expected in cases:
                with self.subTest(reason=reason), \
                     patch('cargo_candidate_graph._fingerprint', side_effect=lambda path: TOOL_HASHES[path.name]), \
                     patch('cargo_candidate_graph.qualify', side_effect=FixtureRejected(reason)), \
                     patch('cargo_candidate_graph.run_captured') as process, \
                     patch('cargo_candidate_graph.read_document') as provider:
                    with self.assertRaisesRegex(GraphRejected, 'closed qualification: ' + expected) as caught:
                        observe(root / 'cargo', root / 'rustc')
                    self.assertNotIn(reason, str(caught.exception))
                    process.assert_not_called(); provider.assert_not_called()

    def test_mocked_negative_outputs_block_before_candidate_api_reads(self):
        # These process/qualification doubles are NEGATIVE boundary tests only.
        # No mocked outcome is evidence of actual native Cargo resolution.
        for mutation, message in (('missing-lock', 'lock output'), ('manifest', 'changed inputs'),
                ('marker', 'unexpected project output'), ('extra-file', 'unexpected project output'),
                ('target', 'artifact/build output'), ('archive', 'artifact/build output'),
                ('source-cache', 'artifact/build output'), ('pruning-progress', 'missing observed index')):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                for name in ('cargo', 'rustc'):
                    path = root / name; path.write_bytes(b'\x7fELFsynthetic-' + name.encode()); path.chmod(0o700)
                def native(command, *, cwd, env, timeout, max_output_bytes):
                    self.assertEqual(command[1], 'generate-lockfile')
                    self.assertNotIn('GH_TOKEN', env); self.assertNotIn('RUSTC_WRAPPER', env)
                    self.assertLessEqual(timeout, 240); self.assertEqual(max_output_bytes, 65536)
                    rows = entries()[:3]
                    for row in rows[1:]: row.pop('dependencies', None)
                    if mutation != 'missing-lock': (cwd / 'Cargo.lock').write_bytes(lock(rows))
                    if mutation == 'manifest': (cwd / 'Cargo.toml').write_bytes(b'changed')
                    if mutation == 'marker': (cwd / 'EXECUTED').touch()
                    if mutation == 'extra-file': (cwd / 'unreviewed.rs').touch()
                    if mutation == 'target': Path(env['CARGO_TARGET_DIR']).mkdir()
                    if mutation == 'archive': (Path(env['CARGO_HOME']) / 'unexpected.crate').touch()
                    if mutation == 'source-cache': (Path(env['CARGO_HOME']) / 'registry/src').mkdir(parents=True)
                    return ''
                proof = {'tools': TOOL_HASHES, 'versions': {},
                    'profile': 'synthetic-cargo-generate-lockfile-age-filtered-only',
                    'leaf_version': '1.0.0', 'excluded_versions': ['1.1.0'], 'lock_sha256': 'f' * 64}
                stats = {'requests': 0, 'artifact_requests': 0, 'index_packages': 0,
                    'index_bytes': 0, 'served_bytes': 0,
                    'pruned_index_versions': [{'synthetic': 'x' * 1000}] * 10000}
                capture = StringIO()
                progress = (patch('cargo_candidate_graph.MetadataGateway.check', return_value=stats)
                            if mutation == 'pruning-progress' else nullcontext())
                with patch('cargo_candidate_graph._fingerprint', side_effect=lambda path: TOOL_HASHES[path.name]), \
                     patch('cargo_candidate_graph.qualify', return_value=proof), \
                     patch('cargo_candidate_graph.run_captured', side_effect=native), \
                     patch('cargo_candidate_graph.read_document') as provider, progress, redirect_stdout(capture):
                    with self.assertRaisesRegex(GraphRejected, message): observe(root / 'cargo', root / 'rustc')
                    provider.assert_not_called()
                if mutation == 'pruning-progress':
                    self.assertLess(len(capture.getvalue().encode()), 2048)
                    summary = json.loads(capture.getvalue())
                    self.assertEqual(summary['http']['pruned_index_versions_count'], 10000)
                    self.assertNotIn('pruned_index_versions', summary['http'])
                    self.assertEqual(summary['selection_qualification']['leaf_version'], '1.0.0')
                    self.assertEqual(summary['selection_qualification']['lock_sha256'], 'f' * 64)

    def test_invalid_or_unknown_tool_bytes_start_no_process_or_socket(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name in ('cargo', 'rustc'):
                path = root / name; path.write_bytes(b'\x7fELFsynthetic-only-' + name.encode()); path.chmod(0o700)
            linked = root / 'linked'; linked.symlink_to(root / 'cargo')
            candidates = [('cargo', root / 'rustc'), (root / 'missing', root / 'rustc'),
                          (linked, root / 'rustc'), (root / 'cargo', root / 'rustc')]
            for cargo, rustc in candidates:
                with self.subTest(cargo=cargo), patch('subprocess.run') as process, patch('socket.socket') as sockets:
                    with self.assertRaises(GraphRejected): observe(cargo, rustc)
                    process.assert_not_called(); sockets.assert_not_called()


if __name__ == '__main__':
    unittest.main(verbosity=2)
