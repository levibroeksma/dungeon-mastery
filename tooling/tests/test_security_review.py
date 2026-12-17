"""Synthetic candidate trees; secrets are assembled, never real or logged."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from security_review import ReviewRejected, review_project, require_clean_review


def repository(base):
    root = base / 'repository'; root.mkdir()
    subprocess.run(['git', 'init', '-q', str(root)], check=True)
    (root / 'README.md').write_text('Synthetic public content\n')
    return root


def locked(root):
    manifest = {'name': 'fixture-root', 'version': '1.0.0', 'devDependencies': {'fixture-parent': '1.0.0'}}
    def package(name, **extra):
        return {'version': '1.0.0', 'resolved': f'https://registry.npmjs.org/{name}/-/{name}-1.0.0.tgz',
                'integrity': 'sha512-' + 'A' * 86 + '==', **extra}
    lock = {'lockfileVersion': 3, 'packages': {'': manifest,
            'node_modules/fixture-parent': package('fixture-parent', dev=True, dependencies={'fixture-leaf': '1.0.0'}),
            'node_modules/fixture-leaf': package('fixture-leaf', dev=True)}}
    for name, value in (('package.json', manifest), ('package-lock.json', lock)):
        (root / name).write_text(json.dumps(value))


def advisory(ecosystem, package, version):
    return {'ecosystem': ecosystem, 'package': package, 'version': version,
            'endpoints': ['https://api.github.com/advisories'],
            'checked_at': 'synthetic', 'findings': []}


class ReviewTests(unittest.TestCase):
    def test_synthetic_secrets_block_without_values_in_report_or_network(self):
        tokens = [b'ghp_' + b'A' * 36, b'github_pat_' + b'B' * 82,
                  b'AKIA' + b'C' * 16, b'-----BEGIN ' + b'PRIVATE KEY-----']
        for token in tokens:
            with self.subTest(shape=token[:4]), tempfile.TemporaryDirectory() as temp:
                root = repository(Path(temp)); (root / 'candidate.txt').write_bytes(b'public\n' + token + b'\n')
                with patch('security_review.fetch_advisories') as lookup:
                    report = review_project(root)
                    self.assertTrue(report['findings']); self.assertEqual(report['findings'][0]['line'], 2)
                    self.assertNotIn(token.decode(), json.dumps(report)); lookup.assert_not_called()
                    with self.assertRaises(ReviewRejected): require_clean_review(root)

    def test_leading_whitespace_path_is_not_trimmed_out_of_inventory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = repository(Path(temp))
            token = b'ghp_' + b'W' * 36
            (root / ' README.md').write_bytes(token)
            self.assertTrue(review_project(root)['findings'])

    def test_secret_in_filename_is_detected_and_redacted(self):
        with tempfile.TemporaryDirectory() as temp:
            root = repository(Path(temp))
            token = 'ghp_' + 'Q' * 36
            (root / (token + '.txt')).write_text('Synthetic body')
            report = review_project(root)
            self.assertTrue(report['findings']); self.assertNotIn(token, json.dumps(report))

    def test_clean_source_and_complete_root_dev_transitive_selection(self):
        with tempfile.TemporaryDirectory() as temp:
            root = repository(Path(temp)); locked(root)
            with patch('security_review.fetch_advisories', side_effect=advisory) as lookup, \
                 patch('security_review.fetch_npm_execution_review', return_value={'install_hooks': [], 'has_bin': False, 'gypfile': False}):
                report = require_clean_review(root)
            self.assertFalse(report['findings']); self.assertEqual(len(report['inventory_sha256']), 64)
            self.assertEqual({call.args for call in lookup.call_args_list},
                             {('npm', 'fixture-parent', '1.0.0'), ('npm', 'fixture-leaf', '1.0.0')})

    def test_caret_security_profile_is_explicit_and_keeps_full_dependency_review(self):
        with tempfile.TemporaryDirectory() as temp:
            root = repository(Path(temp)); locked(root)
            path = root / 'package-lock.json'; data = json.loads(path.read_text())
            data['packages']['node_modules/fixture-parent']['dependencies']['fixture-leaf'] = '^1.0.0'
            path.write_text(json.dumps(data))
            with patch('security_review.fetch_advisories', side_effect=advisory) as lookup, \
                 patch('security_review.fetch_npm_execution_review', return_value={'install_hooks': [], 'has_bin': False, 'gypfile': False}):
                with self.assertRaises(ReviewRejected): review_project(root)
                lookup.assert_not_called()
                report = require_clean_review(root, npm_runtime_caret=True)
                self.assertEqual(report['npm_requirement_profile'], 'stable-runtime-caret-v1')
                self.assertEqual(lookup.call_count, 2)
                for invalid in (1, None, 'true'):
                    with self.assertRaises(ReviewRejected): review_project(root, npm_runtime_caret=invalid)

    def test_all_severities_block_including_transitive_finding(self):
        for severity in ('critical', 'high', 'medium', 'low', 'unknown'):
            with self.subTest(severity=severity), tempfile.TemporaryDirectory() as temp:
                root = repository(Path(temp)); locked(root)
                def lookup(ecosystem, package, version):
                    result = advisory(ecosystem, package, version)
                    if package == 'fixture-leaf': result['findings'] = [{'id': 'GHSA-2345-6789-cfgh', 'severity': severity, 'type': 'reviewed'}]
                    return result
                with patch('security_review.fetch_advisories', side_effect=lookup), \
                     patch('security_review.fetch_npm_execution_review', return_value={'install_hooks': [], 'has_bin': False, 'gypfile': False}):
                    report = review_project(root)
                    self.assertEqual(report['findings'][0]['package'], 'fixture-leaf')
                    with self.assertRaises(ReviewRejected): require_clean_review(root)

    def test_unavailable_evidence_never_becomes_a_clean_report(self):
        with tempfile.TemporaryDirectory() as temp:
            root = repository(Path(temp)); locked(root)
            with patch('security_review.fetch_advisories', side_effect=ValueError('synthetic-private-provider-body')) as lookup, \
                 patch('security_review.fetch_npm_execution_review', return_value={'install_hooks': [], 'has_bin': False, 'gypfile': False}):
                with self.assertRaises(ReviewRejected) as rejected: review_project(root)
                self.assertNotIn('private-provider', str(rejected.exception)); lookup.assert_called_once()

    def test_install_hook_and_native_gyp_are_findings(self):
        for metadata in ({'install_hooks': ['install'], 'has_bin': False, 'gypfile': False},
                         {'install_hooks': [], 'has_bin': True, 'gypfile': True}):
            with self.subTest(metadata=metadata), tempfile.TemporaryDirectory() as temp:
                root = repository(Path(temp)); locked(root)
                with patch('security_review.fetch_advisories', side_effect=advisory), \
                     patch('security_review.fetch_npm_execution_review', return_value=metadata):
                    self.assertTrue(review_project(root)['findings'])

    def test_root_install_hook_blocks_even_without_external_packages(self):
        with tempfile.TemporaryDirectory() as temp:
            root = repository(Path(temp))
            manifest = {'name': 'fixture-root', 'version': '1.0.0', 'scripts': {'install': 'synthetic-private-command'}}
            (root / 'package.json').write_text(json.dumps(manifest))
            (root / 'package-lock.json').write_text(json.dumps({'lockfileVersion': 3, 'packages': {'': manifest}}))
            with patch('security_review.fetch_advisories') as lookup:
                report = review_project(root)
                self.assertTrue(report['findings']); lookup.assert_not_called()
                self.assertNotIn('private-command', json.dumps(report))

    def test_unsupported_or_changed_inputs_block(self):
        for case in ('link', 'oversize', 'missing-lock', 'drift'):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                root = repository(Path(temp))
                if case == 'link': (root / 'link.txt').symlink_to(root / 'README.md')
                if case == 'oversize': (root / 'large.bin').write_bytes(b'x' * (2 * 1024 * 1024 + 1))
                if case == 'missing-lock': (root / 'package.json').write_text('{}')
                if case == 'drift': locked(root)
                def lookup(ecosystem, package, version):
                    (root / 'README.md').write_text('changed during review')
                    return advisory(ecosystem, package, version)
                with patch('security_review.fetch_advisories', side_effect=lookup), \
                     patch('security_review.fetch_npm_execution_review', return_value={'install_hooks': [], 'has_bin': False, 'gypfile': False}):
                    with self.assertRaises(ReviewRejected): review_project(root)

    def test_index_worktree_mismatch_blocks_before_metadata(self):
        for case in ('staged-secret', 'staged-lock'):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                root = repository(Path(temp)); locked(root)
                path = root / ('candidate.txt' if case == 'staged-secret' else 'package-lock.json')
                clean = b'clean candidate' if case == 'staged-secret' else path.read_bytes()
                path.write_bytes((b'ghp_' + b'R' * 36) if case == 'staged-secret' else clean + b' ')
                subprocess.run(['git', '-C', str(root), 'add', str(path)], check=True)
                path.write_bytes(clean)
                with patch('security_review.fetch_advisories', side_effect=advisory) as lookup, \
                     patch('security_review.fetch_npm_execution_review', return_value={'install_hooks': [], 'has_bin': False, 'gypfile': False}):
                    with self.assertRaises(ReviewRejected): review_project(root)
                    lookup.assert_not_called()

    def test_ignored_untracked_excluded_but_force_tracked_files_are_scanned(self):
        with tempfile.TemporaryDirectory() as temp:
            root = repository(Path(temp)); (root / '.gitignore').write_text('local.txt\n')
            token = b'ghp_' + b'Z' * 36; (root / 'local.txt').write_bytes(token)
            self.assertFalse(review_project(root)['findings'])
            subprocess.run(['git', '-C', str(root), 'add', '-f', 'local.txt'], check=True)
            report = review_project(root); self.assertTrue(report['findings'])
            self.assertNotIn(token.decode(), json.dumps(report))


if __name__ == '__main__': unittest.main()
