"""Exact approved review bytes, synthetic metadata and no package execution."""
from contextlib import ExitStack
from datetime import datetime, timezone
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import security_review as review
import vue_hook_disposition as policy

NOW = datetime(2026, 12, 18, tzinfo=timezone.utc)


def candidate(prefix=policy.ROOT):
    root = Path(__file__).resolve().parents[2] / 'docs/supply-chain/reviews/vue-typecheck'
    return {prefix + '/package.json': (root / 'manifest.json').read_bytes(),
            prefix + '/package-lock.json': (root / 'lock.json').read_bytes()}


def capabilities(name, version, **kwargs):
    rule = policy.RULES.get((name, version))
    return ({'install_hooks': ['prepublish'], 'has_bin': False, 'gypfile': False, **rule}
            if rule else {'install_hooks': [], 'has_bin': True, 'gypfile': False})


def advisory(*args):
    return {'findings': []}


class ScopedReviewTests(unittest.TestCase):
    def invoke(self, inputs=None, metadata=capabilities, lookup=advisory, clock=None,
               qualification=None, verify=None):
        inputs = candidate() if inputs is None else inputs
        stack = ExitStack(); self.addCleanup(stack.close)
        snapshot = stack.enter_context(patch.object(review, '_snapshot', return_value=inputs))
        stack.enter_context(patch.object(review, 'fetch_npm_execution_review', side_effect=metadata))
        advisories = stack.enter_context(patch.object(review, 'fetch_advisories', side_effect=lookup))
        now = stack.enter_context(patch.object(review, 'datetime'))
        now.now.side_effect = clock or [NOW, NOW]
        qualify = stack.enter_context(patch.object(review, 'qualify_npm_mode',
                                     side_effect=qualification, return_value={'fresh': 'synthetic'}))
        check = stack.enter_context(patch.object(review, 'verify_npm_qualification', side_effect=verify))
        return lambda: review.review_project('/synthetic', npm_runtime_caret=True, npm_runtime_peers=True), qualify, check, snapshot, advisories

    def test_exact_scope_retains_findings_and_fresh_physical_mode_dispositions(self):
        call, qualify, check, _, lookup = self.invoke()
        report = call()
        self.assertEqual(report['findings'], [])
        self.assertEqual(lookup.call_count, 39)
        self.assertEqual(len(report['finding_dispositions']), 2)
        self.assertEqual({row['finding']['package'] for row in report['finding_dispositions']}, {'csstype', 'vscode-uri'})
        for row in report['finding_dispositions']:
            self.assertEqual(row['finding']['kind'], 'install-capability')
            self.assertEqual(row['finding']['hooks'], ['prepublish'])
            self.assertEqual(row['disposition']['approval']['pr'], 79)
            self.assertEqual(row['contexts'][0]['path'], policy.ROOT)
            self.assertEqual(row['qualification'], {'fresh': 'synthetic'})
        qualify.assert_called_once_with(); check.assert_called_once_with({'fresh': 'synthetic'})

    def test_other_graph_context_prevents_transfer(self):
        call, qualify, _, _, _ = self.invoke(candidate() | candidate('other'))
        report = call()
        self.assertTrue(report['findings'])
        self.assertEqual(report['finding_dispositions'], [])
        qualify.assert_not_called()

    def test_changed_graph_hash_blocks_before_network(self):
        inputs = candidate(); inputs[policy.ROOT + '/package.json'] += b' '
        call, qualify, _, _, lookup = self.invoke(inputs)
        self.assertTrue(call()['findings'])
        qualify.assert_not_called(); lookup.assert_not_called()

    def test_command_source_sri_missing_hook_extra_hook_gyp_and_bin_drift_block(self):
        cases = ({'source': 'https://invalid.invalid'}, {'integrity': 'bad'}, {'hook_sha256': {}},
                 {'hook_sha256': {'prepublish': '0' * 64}}, {'install_hooks': []},
                 {'install_hooks': ['prepublish', 'install']}, {'gypfile': True}, {'has_bin': True})
        for changes in cases:
            with self.subTest(changes=changes):
                def metadata(name, version, **kwargs):
                    result = capabilities(name, version)
                    if name == 'csstype': result.update(changes)
                    return result
                call, qualify, _, _, _ = self.invoke(metadata=metadata)
                report = call()
                self.assertTrue(report['findings']); self.assertEqual(report['finding_dispositions'], [])
                qualify.assert_not_called()

    def test_other_advisory_or_hook_stays_blocking_without_native_qualification(self):
        for case in ('advisory', 'hook'):
            with self.subTest(case=case):
                def metadata(name, version, **kwargs):
                    result = capabilities(name, version)
                    if case == 'hook' and name == 'typescript': result['install_hooks'] = ['install']
                    return result
                def lookup(ecosystem, name, version):
                    return {'findings': [{'severity': 'low', 'id': 'synthetic', 'type': 'reviewed'}]
                            if case == 'advisory' and name == 'typescript' else []}
                call, qualify, _, _, _ = self.invoke(metadata=metadata, lookup=lookup)
                self.assertTrue(call()['findings']); qualify.assert_not_called()

    def test_expired_and_crossing_expiry_do_not_dispose(self):
        for clock in ([policy.EXPIRES_AT, policy.EXPIRES_AT], [NOW, policy.EXPIRES_AT]):
            with self.subTest(clock=clock):
                call, qualify, _, _, _ = self.invoke(clock=clock)
                report = call()
                self.assertTrue(report['findings']); self.assertEqual(report['finding_dispositions'], [])
                if clock[0] == policy.EXPIRES_AT: qualify.assert_not_called()

    def test_missing_physical_proof_or_identity_drift_rejects(self):
        for failures in ({'qualification': ValueError('synthetic')}, {'verify': ValueError('synthetic')}):
            with self.subTest(failures=failures):
                call, _, _, _, _ = self.invoke(**failures)
                with self.assertRaises(review.ReviewRejected): call()

    def test_candidate_drift_during_qualification_rejects(self):
        call, _, _, snapshot, _ = self.invoke()
        snapshot.side_effect = [candidate(), candidate() | {'extra.txt': b'changed'}]
        with self.assertRaises(review.ReviewRejected): call()

    def test_unapproved_path_keeps_default_hook_block(self):
        call, qualify, _, _, _ = self.invoke(candidate('other'))
        report = call()
        self.assertTrue(report['findings']); self.assertEqual(report['finding_dispositions'], [])
        qualify.assert_not_called()
