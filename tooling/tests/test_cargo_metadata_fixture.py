"""Synthetic boundary tests only; discovery must never execute native Cargo."""
from datetime import datetime, timezone
import http.client
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cargo_metadata_fixture as fixture_module
from cargo_metadata_fixture import (
    FixtureRejected, SparseFixture, qualify, qualify_age_filtered, validate_lock, CHECKSUMS, SOURCE,
)


def valid_lock():
    root = ('version = 3\n[[package]]\nname="metadata-fixture-root"\nversion="0.0.0"\n'
            'dependencies=["metadata-fixture-dev","metadata-fixture-optional",'
            '"metadata-fixture-parent","metadata-fixture-target"]\n')
    for name, checksum in sorted(CHECKSUMS.items()):
        version = '1.1.0' if name == 'metadata-fixture-leaf' else '1.0.0'
        root += f'[[package]]\nname="{name}"\nversion="{version}"\nsource="{SOURCE}"\nchecksum="{checksum}"\n'
        if name == 'metadata-fixture-parent':
            root += 'dependencies=["metadata-fixture-build","metadata-fixture-leaf"]\n'
    return root.encode()


class BoundaryTests(unittest.TestCase):
    def test_filtered_fixture_uses_observed_canonical_utc_second_timestamps(self):
        checked = datetime(2026, 12, 20, 16, 0, 0, 123456, tzinfo=timezone.utc)
        with SparseFixture() as fixture:
            path = '/index/me/ta/metadata-fixture-leaf'
            original = fixture.documents[path]
            filtered, excluded = fixture_module._age_filtered_leaf(original, checked)
            kept = json.loads(filtered)
            self.assertEqual(kept['vers'], '1.0.0')
            self.assertEqual(kept['pubtime'], '2026-12-18T15:00:00Z')
            self.assertEqual([row['version'] for row in excluded], ['1.1.0'])
            self.assertEqual(excluded[0]['index_pubtime'], '2026-12-20T15:00:00Z')
            unchanged = dict(kept); unchanged.pop('pubtime')
            self.assertEqual(unchanged, json.loads(original.splitlines()[0]))

    def test_filtered_qualification_keeps_default_lock_contract_and_starts_no_unknown_tools(self):
        original = valid_lock(); old = original.replace(b'1.1.0', b'1.0.0')
        validate_lock(original)
        with self.assertRaises(FixtureRejected): validate_lock(old)
        validate_lock(old, leaf_version='1.0.0')
        with self.assertRaises(FixtureRejected): validate_lock(original, leaf_version='1.0.0')
        with patch('cargo_metadata_fixture.run_captured') as process, patch('cargo_metadata_fixture.SparseFixture') as server:
            with self.assertRaises(FixtureRejected): qualify_age_filtered(Path('/missing/cargo'), Path('/missing/rustc'))
            process.assert_not_called(); server.assert_not_called()

    def test_invalid_tools_start_no_process_or_server(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            executable = base / 'cargo'; executable.write_bytes(b'#!/bin/sh\nexit 0\n'); executable.chmod(0o700)
            linked = base / 'linked'; linked.symlink_to(executable)
            for candidate in ('cargo', base / 'missing', executable, linked):
                with self.subTest(candidate=candidate), patch('cargo_metadata_fixture.run_captured') as process, patch('cargo_metadata_fixture.SparseFixture') as server:
                    with self.assertRaises(FixtureRejected): qualify(candidate, base / 'rustc')
                    process.assert_not_called(); server.assert_not_called()

    def test_runner_rejects_missing_or_changed_results_and_ignores_inherited_environment(self):
        # These deliberately mocked negative runs can never establish native proof.
        for mutation in ('missing-lock', 'malformed-lock', 'manifest', 'marker', 'target', 'archive', 'version'):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as temp:
                base = Path(temp)
                for name in ('cargo', 'rustc'):
                    path = base / name; path.write_bytes(b'\x7fELFsynthetic-not-executed'); path.chmod(0o700)
                observed = []
                def native(command, *, cwd, env, timeout, max_output_bytes):
                    observed.append(command)
                    self.assertEqual(timeout, 60); self.assertEqual(max_output_bytes, 65536)
                    self.assertNotIn('RUSTC_WRAPPER', env); self.assertNotIn('CARGO_REGISTRIES_CRATES_IO_INDEX', env)
                    self.assertNotIn('GH_TOKEN', env)
                    self.assertNotEqual(env['HOME'], '/poison-home')
                    if command[-1] == '--version':
                        return 'malformed' if mutation == 'version' else Path(command[0]).name + ' 1.85.0 (synthetic)'
                    self.assertEqual(command[1], 'generate-lockfile')
                    if mutation != 'missing-lock':
                        (cwd / 'Cargo.lock').write_bytes(b'invalid' if mutation == 'malformed-lock' else valid_lock())
                    if mutation == 'manifest': (cwd / 'Cargo.toml').write_bytes(b'changed')
                    if mutation == 'marker': (cwd / 'EXECUTED').touch()
                    if mutation == 'target': Path(env['CARGO_TARGET_DIR']).mkdir()
                    if mutation == 'archive': (Path(env['CARGO_HOME']) / 'unexpected.crate').touch()
                    return ''
                poison = {'HOME': '/poison-home', 'RUSTC_WRAPPER': '/poison-wrapper',
                          'GH_TOKEN': 'synthetic-not-a-secret',
                          'CARGO_REGISTRIES_CRATES_IO_INDEX': 'http://outside.invalid'}
                with patch.dict('os.environ', poison), patch('cargo_metadata_fixture.run_captured', side_effect=native):
                    with self.assertRaises(FixtureRejected): qualify(base / 'cargo', base / 'rustc')
                self.assertTrue(observed)
                self.assertEqual(len(observed), 2 if mutation == 'version' else 3)

    def test_fixed_metadata_is_served_without_artifact_bodies(self):
        with SparseFixture() as fixture:
            connection = http.client.HTTPConnection('127.0.0.1', fixture.port, timeout=2)
            connection.request('GET', '/index/config.json')
            response = connection.getresponse(); config = json.loads(response.read())
            self.assertEqual(response.status, 200)
            self.assertEqual(config, {'dl': fixture.origin + '/artifacts', 'api': fixture.origin + '/api'})
            connection.close()
            connection = http.client.HTTPConnection('127.0.0.1', fixture.port, timeout=2)
            connection.request('GET', '/index/me/ta/metadata-fixture-leaf')
            response = connection.getresponse()
            versions = [json.loads(line)['vers'] for line in response.read().splitlines()]
            self.assertEqual(response.status, 200); self.assertEqual(versions, ['1.0.0', '1.1.0'])
            connection.close()
            report = fixture.check()
            self.assertEqual(report['requests'], 2); self.assertEqual(report['artifact_requests'], 0)

    def test_artifact_unknown_foreign_and_connect_requests_poison_qualification(self):
        cases = [('GET', '/artifacts/metadata-fixture-parent/1.0.0/download', {}),
                 ('GET', '/unknown', {}), ('GET', 'file:/index/config.json', {}),
                 ('GET', 'http://[broken', {}), ('GET', 'http://outside.invalid/index/config.json', {}),
                 ('GET', '/index/config.json', {'Host': 'outside.invalid'}),
                 ('CONNECT', 'outside.invalid:443', {}),
                 ('POST', '/index/config.json', {}),
                 ('GET', '/index/config.json', {'Content-Length': '1'})]
        for method, path, headers in cases:
            with self.subTest(method=method, path=path), SparseFixture() as fixture:
                connection = http.client.HTTPConnection('127.0.0.1', fixture.port, timeout=2)
                connection.putrequest(method, path, skip_host=True)
                connection.putheader('Host', headers.get('Host', f'127.0.0.1:{fixture.port}'))
                for key, value in headers.items():
                    if key != 'Host': connection.putheader(key, value)
                connection.endheaders()
                response = connection.getresponse(); self.assertNotEqual(response.status, 200)
                self.assertEqual(response.read(), b''); connection.close()
                with self.assertRaises(FixtureRejected): fixture.check()

    def test_finite_request_budget_rejects_excess(self):
        with SparseFixture() as fixture:
            for unused in range(65):
                connection = http.client.HTTPConnection('127.0.0.1', fixture.port, timeout=2)
                connection.request('GET', '/index/config.json')
                response = connection.getresponse(); response.read(); connection.close()
            self.assertEqual(response.status, 403)
            with self.assertRaises(FixtureRejected): fixture.check()

    def test_lock_exact_identity_checksum_source_and_edges(self):
        report = validate_lock(valid_lock())
        self.assertEqual(len(report), 7)
        for old, new in [(b'version = 3', b'version = 99'),
                         (b'metadata-fixture-root', b'wrong-root'),
                         (b'1.1.0', b'1.2.0'),
                         (SOURCE.encode(), b'registry+http://outside.invalid'),
                         (next(iter(CHECKSUMS.values())).encode(), b'0' * 64),
                         (b'"metadata-fixture-build","metadata-fixture-leaf"', b'"metadata-fixture-leaf"')]:
            with self.subTest(mutation=new), self.assertRaises(FixtureRejected):
                validate_lock(valid_lock().replace(old, new))
        for body in (b'not toml', b'\xff', valid_lock() + valid_lock(), b'x' * 65537):
            with self.subTest(body=body[:20]), self.assertRaises(FixtureRejected): validate_lock(body)


if __name__ == '__main__':
    unittest.main(verbosity=2)
