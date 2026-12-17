"""Pure publisher capability review over bounded synthetic registry metadata."""
import base64
import hashlib
import io
import json
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_registry import RegistryRejected, fetch_npm_execution_review, fetch_version_metadata
from test_dependency_registry import document, Response, NOW


class ExecutionReviewTests(unittest.TestCase):
    def lookup(self, doc, **kwargs):
        with patch('dependency_registry._read_document', return_value=doc), \
             patch('dependency_registry.datetime') as clock:
            clock.now.return_value = NOW
            return fetch_npm_execution_review('example', '1.2.3', **kwargs)

    def test_installer_capabilities_report_names_not_script_values(self):
        doc = document(); manifest = doc['versions']['1.2.3']
        manifest.update(scripts={'install': 'synthetic-private-command', 'test': 'publisher-dev-only'},
                        bin={'example': 'bin/example.js'}, gypfile=True)
        report = self.lookup(doc)
        self.assertEqual(report['install_hooks'], ['install']); self.assertTrue(report['has_bin'])
        self.assertTrue(report['gypfile']); self.assertNotIn('private-command', json.dumps(report))
        self.assertNotIn('publisher-dev', json.dumps(report))

    def test_malformed_capabilities_or_too_young_metadata_reject(self):
        for fields in ({'scripts': []}, {'scripts': {'install': {}}}, {'bin': None},
                       {'bin': {'example': 1}}, {'gypfile': 'false'}):
            with self.subTest(fields=fields):
                doc = document(); doc['versions']['1.2.3'].update(fields)
                with self.assertRaises(RegistryRejected): self.lookup(doc)
        doc = document(published='2026-12-02T00:00:00Z')
        with self.assertRaises(RegistryRejected): self.lookup(doc)

    def test_complete_root_lifecycle_hook_union_is_disclosed(self):
        for name in ('preinstall', 'install', 'postinstall', 'prepublish', 'preprepare', 'prepare', 'postprepare'):
            with self.subTest(name=name):
                doc = document(); doc['versions']['1.2.3']['scripts'] = {name: 'synthetic command'}
                self.assertEqual(self.lookup(doc)['install_hooks'], [name])

    def bound_document(self):
        doc = document()
        doc['versions']['1.2.3']['dist'] = {
            'tarball': 'https://registry.npmjs.org/example/-/example-1.2.3.tgz',
            'integrity': 'sha512-' + base64.b64encode(b'a' * 64).decode(),
        }
        return doc

    def test_default_contract_ignores_artifact_declaration(self):
        doc = document()
        doc['versions']['1.2.3']['dist'] = {'tarball': 'unsupported'}
        expected = {'metadata_endpoint': 'https://registry.npmjs.org/example',
                    'published_at': '2026-12-01T00:00:00+00:00',
                    'checked_at': NOW.isoformat(), 'install_hooks': [],
                    'has_bin': False, 'gypfile': False}
        self.assertEqual(self.lookup(doc), expected)
        self.assertEqual(self.lookup(doc, include_bindings=False), expected)

    def test_bindings_hash_exact_decoded_utf8_hooks_without_command_output(self):
        hooks = ('preinstall', 'install', 'postinstall', 'prepublish',
                 'preprepare', 'prepare', 'postprepare')
        commands = (' secret-é\r\n', '', 'trailing ', 'line\n',
                    'quoted-"\\', '🐉', ' leading')
        doc = self.bound_document()
        doc['versions']['1.2.3']['scripts'] = dict(zip(hooks, commands))
        doc['versions']['1.2.3']['scripts']['test'] = 'publisher-private-only'
        # JSON escaping must not change the bytes of the decoded script value.
        doc = json.loads(json.dumps(doc, ensure_ascii=True))
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            report = self.lookup(doc, include_bindings=True)
        self.assertEqual(output.getvalue(), '')
        self.assertEqual(report['hook_sha256'], {
            name: hashlib.sha256(command.encode('utf-8')).hexdigest()
            for name, command in zip(hooks, commands)})
        self.assertEqual(report['source'], doc['versions']['1.2.3']['dist']['tarball'])
        self.assertEqual(report['integrity'], doc['versions']['1.2.3']['dist']['integrity'])
        self.assertNotIn('secret', json.dumps(report))
        self.assertNotIn('publisher-private-only', json.dumps(report))
        self.assertEqual({key: value for key, value in report.items()
                          if key not in ('source', 'integrity', 'hook_sha256')}, self.lookup(doc))

    def test_bindings_without_scripts_return_empty_hash_mapping(self):
        self.assertEqual(self.lookup(self.bound_document(), include_bindings=True)['hook_sha256'], {})

    def test_bindings_reject_malformed_scripts_and_artifacts_without_output(self):
        integrity = self.bound_document()['versions']['1.2.3']['dist']['integrity']
        malformed = [{'scripts': []}, {'scripts': {'install': None}},
                     {'scripts': {'test': 7}}, {'scripts': {'install': '\ud800'}},
                     {'dist': None}, {'dist': {}},
                     {'dist': {'tarball': 'https://private.invalid/secret', 'integrity': integrity}},
                     {'dist': {'tarball': 'https://registry.npmjs.org/example/-/example-1.2.3.tgz',
                               'integrity': 'sha512-bad'}}]
        for fields in malformed:
            with self.subTest(fields=repr(fields)):
                doc = self.bound_document()
                doc['versions']['1.2.3'].update(fields)
                output = io.StringIO()
                with redirect_stdout(output), redirect_stderr(output):
                    with self.assertRaises(RegistryRejected) as caught:
                        self.lookup(doc, include_bindings=True)
                self.assertEqual(output.getvalue(), '')
                self.assertNotIn('secret', str(caught.exception))
        with self.assertRaises(RegistryRejected):
            self.lookup(document(), include_bindings=True)

    def test_bindings_preserve_selected_version_identity_and_age_checks(self):
        for change in ('name', 'version', 'young'):
            with self.subTest(change=change):
                doc = self.bound_document()
                if change == 'young':
                    doc['time']['1.2.3'] = '2026-12-02T00:00:00Z'
                else:
                    doc['versions']['1.2.3'][change] = 'other'
                with self.assertRaises(RegistryRejected):
                    self.lookup(doc, include_bindings=True)

    def test_binding_switch_requires_strict_bool_before_transport(self):
        with patch('dependency_registry._read_document') as transport:
            for value in (None, 0, 1, 'true', [], {}):
                with self.subTest(value=value), self.assertRaises(RegistryRejected):
                    fetch_npm_execution_review('example', '1.2.3', include_bindings=value)
            transport.assert_not_called()

    def test_bindings_use_one_canonical_response(self):
        doc = self.bound_document()
        doc['versions']['1.2.3']['scripts'] = {'install': 'exact-command'}
        response = Response(json.dumps(doc).encode())
        with patch('dependency_registry.build_opener') as opener, \
             patch('dependency_registry.datetime') as clock:
            clock.now.return_value = NOW
            opener.return_value.open.return_value = response
            report = fetch_npm_execution_review('example', '1.2.3', include_bindings=True)
        opener.assert_called_once()
        opener.return_value.open.assert_called_once()
        request = opener.return_value.open.call_args.args[0]
        self.assertEqual(request.full_url, report['metadata_endpoint'])
        self.assertEqual(request.full_url, 'https://registry.npmjs.org/example')
        self.assertEqual(report['hook_sha256']['install'], hashlib.sha256(b'exact-command').hexdigest())

    def test_numeric_overflow_in_metadata_never_produces_evidence(self):
        body = json.dumps(document()).encode()[:-1] + b', "extra":1e999}'
        response = Response(body)
        with patch('dependency_registry.build_opener') as opener:
            opener.return_value.open.return_value = response
            with self.assertRaises(RegistryRejected):
                fetch_version_metadata('npm', 'example', '1.2.3', clock=lambda: NOW)


if __name__ == '__main__': unittest.main()
