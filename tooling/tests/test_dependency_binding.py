"""Metadata/lock declaration comparisons use synthetic HTTP and bytes only."""
from dataclasses import replace
from datetime import datetime, timezone
from email.message import Message
import base64
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_registry import (RegistryRejected, RegistryEvidence,
                                 fetch_version_metadata, fetch_declared_artifact)
from dependency_binding import BindingRejected, inspect_locked_registry

NOW = datetime(2026, 12, 3, tzinfo=timezone.utc)
SRI = 'sha512-' + base64.b64encode(bytes(range(64))).decode()
OTHER_SRI = 'sha512-' + base64.b64encode(bytes(reversed(range(64)))).decode()
URI = 'https://registry.npmjs.org/example/-/example-1.2.3.tgz'


def npm_record():
    return {'name': 'example', 'versions': {'1.2.3': {
        'name': 'example', 'version': '1.2.3', 'dist': {'tarball': URI, 'integrity': SRI}}},
        'time': {'1.2.3': '2026-12-01T00:00:00Z'}}


def cargo_record():
    return {'version': {'crate': 'example', 'num': '1.2.3', 'yanked': False,
                        'created_at': '2026-12-01T00:00:00Z', 'checksum': 'a' * 64}}


class Response(io.BytesIO):
    def __init__(self, body, endpoint):
        super().__init__(json.dumps(body).encode())
        self.status = 200
        self.endpoint = endpoint
        self.headers = Message(); self.headers['Content-Type'] = 'application/json'

    def geturl(self):
        return self.endpoint


def lookup(body=None, ecosystem='npm', strict=True):
    endpoint = ('https://registry.npmjs.org/example' if ecosystem == 'npm'
                else 'https://crates.io/api/v1/crates/example/1.2.3')
    opener = Mock(); opener.open.return_value = Response(body or (npm_record() if ecosystem == 'npm'
                                                                else cargo_record()), endpoint)
    with patch('dependency_registry.build_opener', return_value=opener):
        fn = fetch_declared_artifact if strict else fetch_version_metadata
        evidence = fn(ecosystem, 'example', '1.2.3', clock=lambda: NOW)
    return evidence, opener


def npm_inputs(digest=SRI, duplicate=False):
    manifest = {'name': 'root', 'version': '1.0.0', 'dependencies': {'example': '1.2.3'}}
    entry = {'version': '1.2.3', 'resolved': URI, 'integrity': digest}
    packages = {'': manifest, 'node_modules/example': entry}
    if duplicate:
        packages['node_modules/example/node_modules/example'] = dict(entry)
    return json.dumps(manifest).encode(), json.dumps({'lockfileVersion': 3, 'packages': packages}).encode()


def cargo_inputs():
    manifest = b'[package]\nname="root"\nversion="1.0.0"\n'
    lock = ('version=4\n[[package]]\nname="root"\nversion="1.0.0"\n'
            '[[package]]\nname="example"\nversion="1.2.3"\n'
            'source="registry+https://github.com/rust-lang/crates.io-index"\n'
            'checksum="' + 'a' * 64 + '"\n').encode()
    return manifest, lock


class ArtifactTests(unittest.TestCase):
    def test_npm_same_response_supplies_age_and_artifact_without_second_request(self):
        evidence, opener = lookup()
        self.assertEqual(evidence.registry.metadata.version, '1.2.3')
        self.assertEqual(evidence.artifact.source, URI)
        self.assertEqual(evidence.artifact.integrity, SRI)
        self.assertEqual(opener.open.call_count, 1)
        self.assertEqual(opener.open.call_args.args[0].full_url, 'https://registry.npmjs.org/example')

    def test_cargo_checksum_comes_from_version_record(self):
        evidence, opener = lookup(ecosystem='cargo')
        self.assertEqual(evidence.artifact.integrity, 'a' * 64)
        self.assertEqual(evidence.registry.metadata.ecosystem, 'cargo')
        self.assertEqual(opener.open.call_count, 1)
        self.assertFalse(opener.open.call_args.args[0].full_url.endswith('/download'))

    def test_missing_malformed_and_wrong_artifact_sources_fail(self):
        for key, value in [('dist', None), ('integrity', 'sha512-bad'),
                           ('tarball', 'https://evil.invalid/secret'), ('integrity', None)]:
            body = npm_record()
            if key == 'dist': body['versions']['1.2.3']['dist'] = value
            else: body['versions']['1.2.3']['dist'][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(RegistryRejected):
                lookup(body)
        for value in [None, 'bad', 'A' * 64]:
            body = cargo_record(); body['version']['checksum'] = value
            with self.subTest(value=value), self.assertRaises(RegistryRejected):
                lookup(body, ecosystem='cargo')

    def test_age_only_api_remains_compatible_but_strict_api_rejects_missing_artifact(self):
        body = npm_record(); del body['versions']['1.2.3']['dist']
        self.assertIsInstance(lookup(body, strict=False)[0], RegistryEvidence)
        with self.assertRaises(RegistryRejected): lookup(body)


class BindingTests(unittest.TestCase):
    def test_all_locations_compare_with_one_lookup_per_unique_candidate(self):
        evidence = lookup()[0]; fetch = Mock(return_value=evidence)
        manifest, lock = npm_inputs(duplicate=True)
        result = inspect_locked_registry('npm', manifest, lock, lookup=fetch)
        self.assertEqual(len(result.entries), 2)
        self.assertEqual(fetch.call_count, 1)
        self.assertEqual(result.inventory.records[0].declared_integrity, SRI)
        self.assertFalse(hasattr(result, 'safe_to_install'))
        self.assertFalse(hasattr(result, 'complete_graph'))

    def test_cargo_comparison_and_exact_input_binding_are_retained(self):
        from dependency_locks import require_matching_inputs, LockRejected
        manifest, lock = cargo_inputs()
        result = inspect_locked_registry('cargo', manifest, lock, lookup=Mock(return_value=lookup(ecosystem='cargo')[0]))
        self.assertEqual(len(result.entries), 1)
        self.assertIsNone(require_matching_inputs(result.inventory, manifest, lock))
        with self.assertRaises(LockRejected): require_matching_inputs(result.inventory, manifest, lock + b'\n')

    def test_different_registry_and_lock_checksums_reject(self):
        manifest, lock = npm_inputs(digest=OTHER_SRI)
        with self.assertRaises(BindingRejected):
            inspect_locked_registry('npm', manifest, lock, lookup=Mock(return_value=lookup()[0]))

    def test_conflicting_duplicate_location_still_rejects(self):
        manifest, lock = npm_inputs(duplicate=True)
        data = json.loads(lock); data['packages']['node_modules/example/node_modules/example']['integrity'] = OTHER_SRI
        with self.assertRaises(BindingRejected):
            inspect_locked_registry('npm', manifest, json.dumps(data).encode(), lookup=Mock(return_value=lookup()[0]))

    def test_wrong_identity_origin_and_clock_evidence_reject(self):
        valid = lookup()[0]
        for field, value in [('package', 'wrong'), ('version', '2.0.0'), ('ecosystem', 'cargo'),
                             ('registry_url', 'https://evil.invalid'), ('checked_at', datetime(2026, 12, 3))]:
            bad = replace(valid, registry=replace(valid.registry, metadata=replace(valid.registry.metadata, **{field: value})))
            with self.subTest(field=field), self.assertRaises(BindingRejected):
                inspect_locked_registry('npm', *npm_inputs(), lookup=Mock(return_value=bad))

    def test_wrong_endpoint_even_with_matching_metadata_identity_rejects(self):
        valid = lookup()[0]
        for endpoint in ['https://evil.invalid', 'https://registry.npmjs.org/other']:
            bad = replace(valid, registry=replace(valid.registry, endpoint=endpoint))
            with self.subTest(endpoint=endpoint), self.assertRaises(BindingRejected):
                inspect_locked_registry('npm', *npm_inputs(), lookup=Mock(return_value=bad))

    def test_lookup_errors_are_sanitized_and_invalid_inputs_never_lookup(self):
        with self.assertRaises(BindingRejected) as got:
            inspect_locked_registry('npm', *npm_inputs(), lookup=Mock(side_effect=RegistryRejected('secret')))
        self.assertNotIn('secret', str(got.exception))
        fetch = Mock()
        for ecosystem, manifest, lock in [('git', *npm_inputs()), ('npm', b'bad', b'{}')]:
            with self.subTest(ecosystem=ecosystem), self.assertRaises(BindingRejected):
                inspect_locked_registry(ecosystem, manifest, lock, lookup=fetch)
        fetch.assert_not_called()

    def test_default_lookup_uses_strict_artifact_client(self):
        evidence = lookup()[0]
        with patch('dependency_binding.fetch_declared_artifact', return_value=evidence) as fetch:
            result = inspect_locked_registry('npm', *npm_inputs())
        fetch.assert_called_once_with('npm', 'example', '1.2.3')
        self.assertEqual(result.entries[0].entry.package, 'example')


if __name__ == '__main__':
    unittest.main()
