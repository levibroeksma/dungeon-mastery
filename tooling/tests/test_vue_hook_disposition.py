"""Approved data is exact, scoped and expiring; no generic allow-hook surface."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import vue_hook_disposition as policy

NOW=datetime(2026,12,18,tzinfo=timezone.utc)


class DispositionTests(unittest.TestCase):
    def context(self, **changes):
        data=dict(path=policy.ROOT, manifest_sha256=policy.MANIFEST_SHA256,
                  lock_sha256=policy.LOCK_SHA256, profile=policy.PROFILE,
                  location='node_modules/csstype', source=policy.RULES[('csstype','3.2.4')]['source'],
                  integrity=policy.RULES[('csstype','3.2.4')]['integrity'])
        data.update(changes); return policy.PackageContext(**data)

    def metadata(self, **changes):
        rule=policy.RULES[('csstype','3.2.4')]
        data=dict(install_hooks=['prepublish'],gypfile=False,has_bin=False,
                  source=rule['source'],integrity=rule['integrity'],hook_sha256=rule['hook_sha256'])
        data.update(changes);return data

    def test_exact_context_and_command_binding(self):
        ctx=[self.context()]
        self.assertTrue(policy.eligible('npm','csstype','3.2.4',ctx,NOW))
        result=policy.disposition('csstype','3.2.4',ctx,self.metadata(),NOW)
        self.assertEqual(result['approval']['pr'],79)
        self.assertEqual(result['expires_at'],'2026-12-24T13:33:20+00:00')
        self.assertEqual(result['status'],'accepted-disabled-prepublish')

    def test_every_context_must_match_without_transfer(self):
        good=self.context()
        for changes in (dict(path='other'),dict(manifest_sha256='0'*64),dict(lock_sha256='0'*64),
                        dict(profile='exact-v1'),dict(location='node_modules/other/node_modules/csstype'),dict(source='https://invalid.invalid'),dict(integrity='bad')):
            contexts=[good,self.context(**changes)]
            with self.subTest(changes=changes):
                self.assertFalse(policy.eligible('npm','csstype','3.2.4',contexts,NOW))
                self.assertIsNone(policy.disposition('csstype','3.2.4',contexts,self.metadata(),NOW))
        for ecosystem,name,version in [('cargo','csstype','3.2.4'),('npm','csstype','3.2.5'),('npm','unknown','1.0.0')]:
            self.assertFalse(policy.eligible(ecosystem,name,version,[good],NOW))
        self.assertFalse(policy.eligible('npm','csstype','3.2.4',[],NOW))
        self.assertFalse(policy.eligible('npm','csstype','3.2.4',iter(()),NOW))

    def test_unknown_or_missing_hook_source_sri_command_and_native_drift(self):
        for changes in (dict(install_hooks=[]),dict(install_hooks=['install']),
            dict(install_hooks=['prepublish','install']),dict(gypfile=True),dict(has_bin=True),
            dict(source='https://invalid.invalid'),dict(integrity='bad'),dict(hook_sha256={}),
            dict(hook_sha256={'prepublish':'0'*64}),dict(hook_sha256={'prepublish':self.metadata()['hook_sha256']['prepublish'],'install':'0'*64})):
            with self.subTest(changes=changes):
                self.assertIsNone(policy.disposition('csstype','3.2.4',[self.context()],self.metadata(**changes),NOW))

    def test_approval_and_expiry_are_exact_instants(self):
        for now in (datetime(2026,12,17,16,14,50,tzinfo=timezone.utc),
                    datetime(2026,12,24,13,33,20,tzinfo=timezone.utc),
                    datetime(2027,1,1,tzinfo=timezone.utc),datetime(2026,12,18)):
            with self.subTest(now=now):
                self.assertFalse(policy.eligible('npm','csstype','3.2.4',[self.context()],now))
                self.assertIsNone(policy.disposition('csstype','3.2.4',[self.context()],self.metadata(),now))

    def test_literal_reviewed_commands_and_both_packages_bind_to_approved_input_bytes(self):
        review = Path(__file__).resolve().parents[2] / 'docs/supply-chain/reviews/vue-typecheck'
        self.assertEqual(hashlib.sha256((review / 'manifest.json').read_bytes()).hexdigest(), policy.MANIFEST_SHA256)
        self.assertEqual(hashlib.sha256((review / 'lock.json').read_bytes()).hexdigest(), policy.LOCK_SHA256)
        commands = json.loads((review / 'hook-commands.json').read_text())['records']
        lock = json.loads((review / 'lock.json').read_bytes())
        for command in commands:
            name = command['name']; entry = lock['packages']['node_modules/' + name]
            rule = policy.RULES[(name, entry['version'])]
            self.assertEqual(rule['source'], entry['resolved'])
            self.assertEqual(rule['integrity'], entry['integrity'])
            self.assertEqual(rule['hook_sha256'], {'prepublish': hashlib.sha256(command['command'].encode()).hexdigest()})
