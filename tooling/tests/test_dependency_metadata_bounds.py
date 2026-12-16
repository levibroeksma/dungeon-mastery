"""Per-origin metadata budgets, with no live network or package artifacts."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_registry import RegistryRejected, fetch_version_metadata, fetch_cargo_declared_package, _read_document
from test_dependency_registry import Response, document, NOW, NPM, CARGO

CARGO_LIMIT = 2 * 1024 * 1024
NPM_LIMIT = 16 * 1024 * 1024


def padded(value, size):
    body = value if isinstance(value, bytes) else json.dumps(value).encode()
    assert len(body) <= size
    return body + b' ' * (size - len(body))


def lookup(response, ecosystem='npm'):
    opener = Mock(); opener.open.return_value = response
    with patch('dependency_registry.build_opener', return_value=opener):
        return fetch_version_metadata(ecosystem, 'example', '1.2.3', clock=lambda: NOW)


class MetadataBudgetTests(unittest.TestCase):
    def test_npm_accepts_large_full_metadata_through_exact_sixteen_mib(self):
        for size in (CARGO_LIMIT + 1, NPM_LIMIT):
            for declared in (False, True):
                with self.subTest(size=size, declared=declared):
                    body = padded(document(), size)
                    response = Response(body, headers={'Content-Length': str(size)} if declared else {})
                    evidence = lookup(response)
                    self.assertEqual(evidence.metadata.package, 'example')
                    self.assertEqual(evidence.metadata.version, '1.2.3')
                    self.assertEqual(response.reads, [NPM_LIMIT + 1])
                    self.assertTrue(response.closed)

    def test_npm_over_limit_declared_or_streamed_never_returns_evidence(self):
        response = Response(b'{}', headers={'Content-Length': str(NPM_LIMIT + 1)})
        with self.assertRaises(RegistryRejected): lookup(response)
        self.assertEqual(response.reads, [])
        response = Response(b' ' * (NPM_LIMIT + 1))
        with self.assertRaises(RegistryRejected): lookup(response)
        self.assertEqual(response.reads, [NPM_LIMIT + 1])
        self.assertTrue(response.closed)

    def test_cargo_version_limit_stays_two_mib(self):
        response = Response(padded(document('cargo'), CARGO_LIMIT), url=CARGO)
        self.assertEqual(lookup(response, 'cargo').metadata.ecosystem, 'cargo')
        self.assertEqual(response.reads, [CARGO_LIMIT + 1])
        response = Response(b'{}', url=CARGO, headers={'Content-Length': str(CARGO_LIMIT + 1)})
        with self.assertRaises(RegistryRejected): lookup(response, 'cargo')
        self.assertEqual(response.reads, [])
        response = Response(b' ' * (CARGO_LIMIT + 1), url=CARGO)
        with self.assertRaises(RegistryRejected): lookup(response, 'cargo')
        self.assertEqual(response.reads, [CARGO_LIMIT + 1])

    def test_cargo_dependency_response_keeps_its_own_two_mib_limit(self):
        version = document('cargo'); version['version'].update(id=42, checksum='a' * 64, features={})
        for size in (CARGO_LIMIT, CARGO_LIMIT + 1):
            for declared in (False, True):
                with self.subTest(size=size, declared=declared):
                    deps = Response(padded({'dependencies': []}, size), url=CARGO + '/dependencies',
                                    headers={'Content-Length': str(size)} if declared else {})
                    opener = Mock(); opener.open.side_effect = [Response(json.dumps(version).encode(), url=CARGO), deps]
                    with patch('dependency_registry.build_opener', return_value=opener):
                        if size == CARGO_LIMIT:
                            evidence = fetch_cargo_declared_package('example', '1.2.3', clock=lambda: NOW)
                            self.assertEqual(evidence.dependencies, ())
                        else:
                            with self.assertRaises(RegistryRejected):
                                fetch_cargo_declared_package('example', '1.2.3', clock=lambda: NOW)
                    self.assertEqual(deps.reads, [] if size > CARGO_LIMIT and declared else [CARGO_LIMIT + 1])
                    self.assertTrue(deps.closed)

    def test_large_npm_metadata_retains_json_identity_and_age_rejections(self):
        raw = json.dumps(document()).encode()
        duplicate = b'{"name":"example",' + raw[1:]
        constant = b'{"unused":NaN,' + raw[1:]
        missing = document(); del missing['time']
        bodies = (duplicate, constant, missing, document(name='wrong'), document(published='2026-12-02T00:00:00Z'))
        for value in bodies:
            with self.subTest(kind=type(value).__name__):
                response = Response(padded(value, CARGO_LIMIT + 1))
                with self.assertRaises(RegistryRejected): lookup(response)
                self.assertEqual(response.reads, [NPM_LIMIT + 1])

    def test_larger_budget_is_not_selected_by_response_or_lookalike_origin(self):
        response = Response(padded(document('cargo'), CARGO_LIMIT + 1), url=NPM)
        with self.assertRaises(RegistryRejected): lookup(response, 'cargo')
        self.assertEqual(response.reads, [])
        endpoint = 'https://registry.npmjs.org.attacker.invalid/example'
        response = Response(padded(document(), CARGO_LIMIT + 1), url=endpoint,
                            headers={'Content-Length': str(CARGO_LIMIT + 1)})
        opener = Mock(); opener.open.return_value = response
        with patch('dependency_registry.build_opener', return_value=opener), self.assertRaises(RegistryRejected):
            _read_document(endpoint)
        self.assertEqual(response.reads, [])


if __name__ == '__main__': unittest.main()
