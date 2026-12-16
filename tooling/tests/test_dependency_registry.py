"""Hermetic HTTP doubles: no registry or package network access."""
from datetime import datetime, timedelta, timezone
from email.message import Message
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError, URLError
from urllib.request import Request

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_registry import (RegistryRejected, RejectRedirect, fetch_version_metadata,
                                 MAX_BYTES, MAX_NPM_BYTES, TIMEOUT)

NOW = datetime(2026, 12, 3, tzinfo=timezone.utc)
PUBLISHED = '2026-12-01T00:00:00Z'
NPM = 'https://registry.npmjs.org/example'
CARGO = 'https://crates.io/api/v1/crates/example/1.2.3'


def document(ecosystem='npm', name='example', version='1.2.3', published=PUBLISHED):
    if ecosystem == 'npm':
        return {'name': name, 'versions': {version: {'name': name, 'version': version}},
                'time': {version: published}}
    return {'version': {'crate': name, 'num': version, 'created_at': published, 'yanked': False}}


class Response(io.BytesIO):
    def __init__(self, body, url=NPM, status=200, headers=None):
        super().__init__(body)
        self.url, self.status = url, status
        self.headers = Message()
        self.headers['Content-Type'] = 'application/json; charset=utf-8'
        for key, value in (headers or {}).items():
            if key in self.headers:
                del self.headers[key]
            self.headers[key] = value
        self.reads = []

    def geturl(self):
        return self.url

    def read(self, size=-1):
        self.reads.append(size)
        return super().read(size)


class RegistryChecks(unittest.TestCase):
    def lookup(self, response, ecosystem='npm', name='example', version='1.2.3', clock=None):
        opener = Mock()
        opener.open.return_value = response
        with patch('dependency_registry.build_opener', return_value=opener):
            evidence = fetch_version_metadata(ecosystem, name, version, clock=clock or (lambda: NOW))
        return evidence, opener

    def test_npm_evidence_request_headers_and_bounded_read(self):
        response = Response(json.dumps(document()).encode())
        evidence, opener = self.lookup(response)
        self.assertEqual(evidence.endpoint, NPM)
        self.assertEqual(evidence.retrieved_at, NOW)
        self.assertEqual(evidence.metadata.version, '1.2.3')
        self.assertEqual(evidence.metadata.checked_at, NOW)
        request = opener.open.call_args.args[0]
        self.assertEqual(request.full_url, NPM)
        self.assertEqual(request.get_method(), 'GET')
        self.assertEqual(request.get_header('Accept'), 'application/json')
        self.assertEqual(request.get_header('Accept-encoding'), 'identity')
        self.assertIsNone(request.get_header('Authorization'))
        self.assertIsNone(request.data)
        self.assertEqual(opener.open.call_args.kwargs['timeout'], TIMEOUT)
        self.assertEqual(response.reads, [MAX_NPM_BYTES + 1])
        self.assertTrue(response.closed)
        self.assertFalse(hasattr(evidence, 'safe_to_install'))

    def test_scoped_npm_and_cargo_segments_are_encoded(self):
        response = Response(json.dumps(document(name='@scope/name')).encode(),
                            url='https://registry.npmjs.org/%40scope%2Fname')
        evidence, _ = self.lookup(response, name='@scope/name')
        self.assertEqual(evidence.metadata.package, '@scope/name')
        response = Response(json.dumps(document('cargo', version='1.2.3+build.1')).encode(),
                            url=CARGO.replace('1.2.3', '1.2.3%2Bbuild.1'))
        evidence, _ = self.lookup(response, ecosystem='cargo', version='1.2.3+build.1')
        self.assertEqual(evidence.metadata.ecosystem, 'cargo')
        self.assertEqual(response.reads, [MAX_BYTES + 1])

    def test_invalid_identifiers_or_ecosystems_never_open_network(self):
        cases = [('git', 'example', '1.2.3'), ('npm', '../evil', '1.2.3'),
                 ('npm', '@scope/name/extra', '1.2.3'), ('npm', 'example?x=1', '1.2.3'),
                 ('npm', 'example#x', '1.2.3'), ('npm', 'https://evil.invalid', '1.2.3'),
                 ('cargo', 'example/other', '1.2.3'), ('cargo', 'example', 'latest'),
                 ('npm', 'example', '^1.2.3'), ('npm', None, '1.2.3'),
                 ([], 'example', '1.2.3'), ('npm', 'example', '1.2.3/../other')]
        with patch('dependency_registry.build_opener') as build:
            for args in cases:
                with self.subTest(args=args), self.assertRaises(RegistryRejected):
                    fetch_version_metadata(*args, clock=lambda: NOW)
            build.assert_not_called()

    def test_redirect_handler_never_produces_a_followup_request(self):
        handler = RejectRedirect()
        for code in [301, 302, 303, 307, 308]:
            self.assertIsNone(handler.redirect_request(Request(NPM), None, code, 'redirect', {},
                                                       'https://evil.invalid/secret'))

    def test_unexpected_final_url_or_status_fails(self):
        for url, status in [('https://evil.invalid', 200), (NPM + '?x=1', 200),
                            (NPM, 302), (NPM, 404), (NPM, 429), (NPM, 503)]:
            with self.subTest(url=url, status=status), self.assertRaises(RegistryRejected):
                self.lookup(Response(b'{}', url=url, status=status))

    def test_wrong_content_type_charset_and_encoding_fail_before_read(self):
        for headers in [{'Content-Type': 'text/html'}, {'Content-Type': 'application/json; charset=latin1'},
                        {'Content-Encoding': 'gzip'}, {'Content-Type': 'application/octet-stream'}]:
            response = Response(b'{}', headers=headers)
            with self.subTest(headers=headers), self.assertRaises(RegistryRejected):
                self.lookup(response)
            self.assertEqual(response.reads, [])
            self.assertTrue(response.closed)

    def test_length_and_body_limits_fail_closed(self):
        for length in [str(MAX_NPM_BYTES + 1), '-1', 'bad']:
            response = Response(b'{}', headers={'Content-Length': length})
            with self.subTest(length=length), self.assertRaises(RegistryRejected):
                self.lookup(response)
            self.assertEqual(response.reads, [])
        with self.assertRaises(RegistryRejected):
            self.lookup(Response(b' ' * (MAX_NPM_BYTES + 1)))
        with self.assertRaises(RegistryRejected):
            self.lookup(Response(b'{}', headers={'Content-Length': '5'}))

    def test_invalid_json_utf8_duplicates_constants_and_top_level_fail(self):
        bodies = [b'bad', b'\xff', b'[]', b'null', b'{"name":"one","name":"two"}',
                  b'{"name":NaN}', b'{"name":Infinity}', b'[' * 2000]
        for body in bodies:
            with self.subTest(body=body[:40]), self.assertRaises(RegistryRejected):
                self.lookup(Response(body))

    def test_transport_errors_are_typed_sanitized_and_not_retried(self):
        secret = 'private-token-never-print'
        errors = [URLError(secret), TimeoutError(secret), OSError(secret),
                  HTTPError(NPM, 429, secret, {}, None)]
        for error in errors:
            opener = Mock(); opener.open.side_effect = error
            with patch('dependency_registry.build_opener', return_value=opener):
                with self.subTest(error=type(error).__name__), self.assertRaises(RegistryRejected) as got:
                    fetch_version_metadata('npm', 'example', '1.2.3', clock=lambda: NOW)
                self.assertNotIn(secret, str(got.exception))
                self.assertEqual(opener.open.call_count, 1)

    def test_read_errors_also_hide_response_details(self):
        response = Response(b'{}'); response.read = Mock(side_effect=OSError('secret'))
        with self.assertRaises(RegistryRejected) as got:
            self.lookup(response)
        self.assertNotIn('secret', str(got.exception))
        self.assertTrue(response.closed)

    def test_metadata_validation_still_rejects_mismatch_missing_time_and_young(self):
        for body in [document(name='wrong'), document(published=None),
                     document(published='2026-12-02T00:00:00Z')]:
            with self.subTest(body=body), self.assertRaises(RegistryRejected):
                self.lookup(Response(json.dumps(body).encode()))

    def test_clock_is_validated_before_io_and_after_fetch(self):
        with patch('dependency_registry.build_opener') as build:
            with self.assertRaises(RegistryRejected):
                fetch_version_metadata('npm', 'example', '1.2.3', clock=lambda: datetime(2026, 12, 3))
            build.assert_not_called()
        times = iter([NOW, NOW - timedelta(seconds=1)])
        with self.assertRaises(RegistryRejected):
            self.lookup(Response(json.dumps(document()).encode()), clock=lambda: next(times))

    def test_noncallable_clock_is_rejected_before_io(self):
        with patch('dependency_registry.build_opener') as build:
            for clock in [False, 'not-a-clock', 123]:
                with self.subTest(clock=clock), self.assertRaises(RegistryRejected):
                    fetch_version_metadata('npm', 'example', '1.2.3', clock=clock)
            build.assert_not_called()

    def test_default_clock_uses_real_aware_utc_at_retrieval(self):
        fake = Mock(); fake.now.side_effect = [NOW, NOW + timedelta(seconds=2)]
        response = Response(json.dumps(document()).encode())
        opener = Mock(); opener.open.return_value = response
        with patch('dependency_registry.datetime', fake), patch('dependency_registry.build_opener', return_value=opener):
            evidence = fetch_version_metadata('npm', 'example', '1.2.3')
        self.assertEqual(evidence.retrieved_at, NOW + timedelta(seconds=2))
        self.assertEqual(evidence.metadata.checked_at, evidence.retrieved_at)
        self.assertEqual(fake.now.call_args.args, (timezone.utc,))


if __name__ == '__main__':
    unittest.main()
