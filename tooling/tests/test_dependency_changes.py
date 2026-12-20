"""Declared graph review from immutable inputs; no registry or package execution."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_dependency_install import Fixture
import tempfile
import subprocess
import os
from dependency_graph import GraphRejected, inspect_cargo_edges


class CargoSelectionTests(unittest.TestCase):
    def test_hidden_selection_tables_reject_before_registry_or_native(self):
        manifest = b'[package]\nname="root"\nversion="1.0.0"\n'
        lock = b'version=3\n[[package]]\nname="root"\nversion="1.0.0"\n'
        for extra in (b'[dev_dependencies]\nignored="=1.0.0"\n',
                      b'[build_dependencies]\nignored="=1.0.0"\n',
                      b'[package.metadata]\nx=1\n[workspace]\n',
                      b'[features]\ndefault=[]\n',
                      b'[target.wasm32.dependencies]\nx="=1.0.0"\n'):
            with self.subTest(extra=extra), self.assertRaises(GraphRejected):
                inspect_cargo_edges(manifest + extra, lock)
        with self.assertRaises(GraphRejected):
            inspect_cargo_edges(manifest + b'workspace="../unreviewed"\n', lock)


class ChangeTests(unittest.TestCase):
    def pair(self, ecosystem):
        temp = tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        fixture = Fixture(Path(temp.name), ecosystem)
        return {fixture.manifest_name: fixture.manifest, fixture.lock_name: fixture.lock}

    def compare(self, base, head):
        from dependency_changes import compare_inputs
        return compare_inputs(base, head)

    def test_unchanged_graph_and_byte_only_drift_are_distinct(self):
        for ecosystem in ('npm', 'cargo'):
            base = self.pair(ecosystem)
            report = self.compare(base, base)
            self.assertEqual(report['changes'], [])
            key = 'package-lock.json' if ecosystem == 'npm' else 'Cargo.lock'
            head = dict(base); head[key] += b'\n'
            change = self.compare(base, head)['changes'][0]
            self.assertEqual(change['removed'], [])
            self.assertEqual(change['added'], [])
            self.assertNotEqual(change['before']['lock_sha256'], change['after']['lock_sha256'])

    def test_npm_transitive_integrity_and_directness_changes_are_visible(self):
        base = self.pair('npm'); head = dict(base)
        lock = json.loads(head['package-lock.json'])
        lock['packages']['node_modules/fixture-leaf']['integrity'] = 'sha512-' + 'A'*86 + '=='
        head['package-lock.json'] = json.dumps(lock).encode()
        change = self.compare(base, head)['changes'][0]
        self.assertEqual(change['added'][0]['package'], 'fixture-leaf')
        self.assertEqual(change['added'][0]['roles'], ['transitive'])
        root = json.loads(head['package.json']); root['dependencies']['fixture-leaf'] = '1.0.0'
        lock['packages'][''] = root
        head = {'package.json': json.dumps(root).encode(), 'package-lock.json': json.dumps(lock).encode()}
        self.assertEqual(self.compare(base, head)['changes'][0]['added'][0]['roles'], ['direct', 'transitive'])

    def test_addition_removal_and_incomplete_inputs(self):
        for ecosystem in ('npm', 'cargo'):
            pair = self.pair(ecosystem)
            self.assertIsNone(self.compare({}, pair)['changes'][0]['before'])
            self.assertIsNone(self.compare(pair, {})['changes'][0]['after'])
            from dependency_changes import ChangesRejected
            for name in pair:
                with self.assertRaises(ChangesRejected): self.compare(pair, {name: pair[name]})

    def test_worker_presence_is_blocked_not_host_build_proof(self):
        pair = {'apps/api/' + k: v for k, v in self.pair('cargo').items()}
        report = self.compare({}, pair)
        self.assertEqual(report['worker']['status'], 'blocked-build-profile-required')
        self.assertEqual(report['worker']['manifests'], ['apps/api/Cargo.toml'])
        self.assertEqual(self.compare({}, {})['worker']['status'], 'not-applicable-no-worker-manifest')


class ImmutableRevisionTests(unittest.TestCase):
    def test_real_commit_blobs_ignore_worktree_and_reject_refs_and_links(self):
        from dependency_changes import compare_revisions, ChangesRejected
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            env = {'PATH': os.defpath, 'HOME': temp, 'GIT_CONFIG_NOSYSTEM': '1',
                   'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_AUTHOR_NAME': 'Synthetic fixture',
                   'GIT_COMMITTER_NAME': 'Synthetic fixture',
                   'GIT_AUTHOR_EMAIL': 'fixture@example.invalid',
                   'GIT_COMMITTER_EMAIL': 'fixture@example.invalid'}
            def git(*args):
                return subprocess.check_output(['git', *args], cwd=root, env=env,
                                               stderr=subprocess.DEVNULL).decode().strip()
            git('init', '-q')
            (root / 'note').write_text('synthetic')
            git('add', '.'); git('commit', '-qm', 'empty dependency base')
            base = git('rev-parse', 'HEAD')
            fixture = Fixture(root, 'npm')
            for path in fixture.project.iterdir(): path.rename(root / path.name)
            fixture.project.rmdir()
            git('add', '.'); git('commit', '-qm', 'add synthetic locked graph')
            head = git('rev-parse', 'HEAD')
            git('replace', base, head)
            (root / 'package-lock.json').write_text('uncommitted corrupt lock')
            report = compare_revisions(root, base, head)
            self.assertEqual(report['base'], base)
            self.assertEqual(len(report['changes'][0]['added']), 2)
            for revision in ('HEAD', '--help', head + '^', '0'*40):
                with self.subTest(revision=revision), self.assertRaises(ChangesRejected):
                    compare_revisions(root, base, revision)
            (root / 'package-lock.json').unlink()
            (root / 'package-lock.json').symlink_to('elsewhere')
            git('add', '.'); git('commit', '-qm', 'synthetic forbidden link')
            with self.assertRaises(ChangesRejected):
                compare_revisions(root, head, git('rev-parse', 'HEAD'))


if __name__ == '__main__': unittest.main()
