"""Pure publisher capability review over bounded synthetic registry metadata."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_registry import RegistryRejected, fetch_npm_execution_review, fetch_version_metadata
from test_dependency_registry import document, Response, NOW


class ExecutionReviewTests(unittest.TestCase):
    def lookup(self, doc):
        with patch('dependency_registry._read_document', return_value=doc), \
             patch('dependency_registry.datetime') as clock:
            clock.now.return_value = NOW
            return fetch_npm_execution_review('example', '1.2.3')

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

    def test_numeric_overflow_in_metadata_never_produces_evidence(self):
        body = json.dumps(document()).encode()[:-1] + b', "extra":1e999}'
        response = Response(body)
        with patch('dependency_registry.build_opener') as opener:
            opener.return_value.open.return_value = response
            with self.assertRaises(RegistryRejected):
                fetch_version_metadata('npm', 'example', '1.2.3', clock=lambda: NOW)


if __name__ == '__main__': unittest.main()
