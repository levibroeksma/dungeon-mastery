"""Synthetic peers exercise every pre-native correlation boundary; native opt-in."""
import hashlib
import io
from contextlib import redirect_stdout
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_install import InstallRejected, install_locked
from dependency_graph import inspect_npm_edges
from dependency_registry import RegistryRejected, fetch_npm_declared_package
from security_review import ReviewRejected, require_clean_review
from test_dependency_npm_caret import CaretFixture
from test_dependency_install import archive, NOW, YOUNG
from test_security_review import advisory


class PeerFixture(CaretFixture):
    def __init__(self, base, optional=False, present=True):
        super().__init__(base, '1.0.0')
        record = self.record()
        record['dependencies'] = {}
        record['peerDependencies'] = {'fixture-leaf': '>=1.0.0'}
        if optional: record['peerDependenciesMeta'] = {'fixture-leaf': {'optional': True}}
        def change(data):
            entry = data['packages']['node_modules/fixture-parent']
            entry['dependencies'] = {}
            entry['peerDependencies'] = record['peerDependencies']
            if optional: entry['peerDependenciesMeta'] = record['peerDependenciesMeta']
            if not present: del data['packages']['node_modules/fixture-leaf']
        self.lock_update(change)
        if optional and present:
            # npm does not auto-install an optional peer. Select this supplied
            # provider as a normal root too, matching the real TypeScript use case.
            root = json.loads(self.manifest)
            root['dependencies']['fixture-leaf'] = '1.0.0'
            self.manifest = json.dumps(root).encode()
            (self.project / self.manifest_name).write_bytes(self.manifest)
            self.lock_update(lambda data: data['packages'].update({'': root}))
        self.archive_peers()

    def archive_peers(self, requirement=None, optional=None):
        manifest = {k: v for k, v in self.record().items() if k != 'dist'}
        if requirement is not None: manifest['peerDependencies'] = {'fixture-leaf': requirement}
        if optional is not None: manifest['peerDependenciesMeta'] = {'fixture-leaf': {'optional': optional}}
        self.replace_archive('fixture-parent', archive({
            'package.json': json.dumps(manifest).encode(), 'payload.txt': self.payload}, 'package'))

    def lookup(self, ecosystem, name, version, *, npm_runtime_caret=False, npm_runtime_peers=False):
        assert ecosystem == 'npm'
        with patch('dependency_registry._read_document', side_effect=lambda url: self.documents[url]):
            return fetch_npm_declared_package(name, version, clock=lambda: NOW,
                runtime_caret=npm_runtime_caret, runtime_peers=npm_runtime_peers)

    def install(self, destination, *, caret=True, peers=True, ecosystem='npm'):
        return install_locked(ecosystem, self.project, destination,
            manifest_sha256=hashlib.sha256(self.manifest).hexdigest(),
            lock_sha256=hashlib.sha256(self.lock).hexdigest(),
            npm_runtime_caret=caret, npm_runtime_peers=peers)


class BoundaryTests(unittest.TestCase):
    def reject(self, fixture, *, local=False, metadata=False, **options):
        destination = fixture.project.parent / 'result'
        lookup, artifacts = fixture.seams()
        with lookup as fetched, artifacts as downloaded, patch('dependency_install._materialize') as native:
            with self.assertRaises(InstallRejected): fixture.install(destination, **options)
            native.assert_not_called()
            if local: fetched.assert_not_called()
            if local or metadata: downloaded.assert_not_called()
        self.assertFalse(destination.exists())

    def test_explicit_flags_and_unchanged_defaults(self):
        for caret, peers, ecosystem in ((False, False, 'npm'), (True, False, 'npm'),
                (False, True, 'npm'), (True, 1, 'npm'), (1, True, 'npm'),
                (True, None, 'npm'), (True, 'true', 'npm'), (True, True, 'cargo')):
            with self.subTest(caret=caret, peers=peers, ecosystem=ecosystem), tempfile.TemporaryDirectory() as temp:
                self.reject(PeerFixture(Path(temp)), local=True, caret=caret, peers=peers, ecosystem=ecosystem)

    def test_root_peers_missing_required_bad_optional_and_peer_local(self):
        for case in ('root', 'required', 'optional-bad', 'local', 'nearest'):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                fixture = PeerFixture(Path(temp), optional=case == 'optional-bad', present=case != 'required')
                def change(data):
                    packages = data['packages']; parent = packages['node_modules/fixture-parent']
                    if case == 'root': packages['']['peerDependencies'] = {'fixture-leaf': '*'}
                    if case == 'optional-bad': parent['peerDependencies'] = {'fixture-leaf': '>=2.0.0'}
                    if case == 'local': packages['node_modules/fixture-parent/node_modules/fixture-leaf'] = dict(packages['node_modules/fixture-leaf'])
                    if case == 'nearest':
                        # Both ancestors supply leaf: do not skip the wrong closer one.
                        packages['']['dependencies']['fixture-wrapper'] = '1.0.0'
                        wrapper = dict(packages['node_modules/fixture-leaf'])
                        wrapper.update(resolved='https://registry.npmjs.org/fixture-wrapper/-/fixture-wrapper-1.0.0.tgz',
                                       dependencies={'fixture-parent': '1.0.0'})
                        packages['node_modules/fixture-wrapper'] = wrapper
                        nested = 'node_modules/fixture-wrapper/node_modules/'
                        packages[nested + 'fixture-parent'] = dict(parent, peerDependencies={'fixture-leaf': '<2'})
                        packages[nested + 'fixture-leaf'] = dict(packages['node_modules/fixture-leaf'],
                            version='2.0.0', resolved='https://registry.npmjs.org/fixture-leaf/-/fixture-leaf-2.0.0.tgz')
                fixture.lock_update(change)
                if case == 'nearest':
                    root = json.loads(fixture.manifest)
                    root['dependencies']['fixture-wrapper'] = '1.0.0'
                    fixture.manifest = json.dumps(root).encode()
                    (fixture.project / fixture.manifest_name).write_bytes(fixture.manifest)
                self.reject(fixture, local=True)

    def test_registry_requires_raw_requirement_and_optional_marker_identity(self):
        for case in ('requirement', 'optional'):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                fixture = PeerFixture(Path(temp))
                if case == 'requirement': fixture.record()['peerDependencies'] = {'fixture-leaf': '*'}
                else: fixture.record()['peerDependenciesMeta'] = {'fixture-leaf': {'optional': True}}
                self.reject(fixture, metadata=True)

    def test_each_duplicate_locked_location_must_match_fresh_registry_peers(self):
        with tempfile.TemporaryDirectory() as temp:
            fixture = PeerFixture(Path(temp))
            fixture.record('fixture-leaf')['dependencies'] = {'fixture-parent': '1.0.0'}
            def change(data):
                packages = data['packages']
                packages['node_modules/fixture-leaf']['dependencies'] = {'fixture-parent': '1.0.0'}
                packages['node_modules/fixture-leaf/node_modules/fixture-parent'] = dict(
                    packages['node_modules/fixture-parent'], peerDependencies={'fixture-leaf': '*'})
            fixture.lock_update(change)
            graph = inspect_npm_edges(fixture.manifest, fixture.lock, runtime_caret=True, runtime_peers=True)
            self.assertEqual(len(graph.inventory.records), 3)
            self.reject(fixture, metadata=True)

    def test_single_registry_response_preserves_raw_peers_and_normalizes_required(self):
        with tempfile.TemporaryDirectory() as temp:
            fixture = PeerFixture(Path(temp))
            with patch('dependency_registry._read_document', side_effect=lambda url: fixture.documents[url]) as transport:
                evidence = fetch_npm_declared_package('fixture-parent', '1.0.0', clock=lambda: NOW,
                                                      runtime_caret=True, runtime_peers=True)
            transport.assert_called_once_with('https://registry.npmjs.org/fixture-parent')
            self.assertEqual(evidence.dependencies, ())
            self.assertEqual(evidence.peers, (('fixture-leaf', '>=1.0.0', False),))

    def test_correct_sri_archive_cannot_change_peers(self):
        for case in ('requirement', 'optional'):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                fixture = PeerFixture(Path(temp))
                fixture.archive_peers(requirement='*' if case == 'requirement' else None,
                                      optional=True if case == 'optional' else None)
                self.reject(fixture)

    def test_missing_young_provider_changed_inputs_bad_bytes(self):
        for case in ('missing', 'young', 'manifest', 'lock', 'bytes'):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                fixture = PeerFixture(Path(temp))
                if case == 'missing': del fixture.documents['https://registry.npmjs.org/fixture-leaf']
                if case == 'young': fixture.documents['https://registry.npmjs.org/fixture-leaf']['time']['1.0.0'] = YOUNG
                if case in ('manifest', 'lock'):
                    path = fixture.project / (fixture.manifest_name if case == 'manifest' else fixture.lock_name)
                    path.write_bytes(path.read_bytes() + b' ')
                if case == 'bytes': fixture.artifacts[next(iter(fixture.artifacts))] += b'bad'
                self.reject(fixture, local=case in ('manifest', 'lock'), metadata=case in ('missing', 'young'))

    def test_registry_validates_profile_before_transport_and_peer_shape(self):
        for caret, peers in ((False, True), (True, 1), (1, True)):
            with patch('dependency_registry._read_document') as transport:
                with self.assertRaises(RegistryRejected):
                    fetch_npm_declared_package('fixture-parent', '1.0.0', runtime_caret=caret, runtime_peers=peers)
                transport.assert_not_called()
        for value in (1, None, 'true'):
            with tempfile.TemporaryDirectory() as temp:
                fixture = PeerFixture(Path(temp))
                fixture.record()['peerDependenciesMeta'] = {'fixture-leaf': {'optional': value}}
                self.reject(fixture, metadata=True)

    def test_security_reader_uses_same_graph_and_reviews_all_selected_only(self):
        for present in (True, False):
            with self.subTest(present=present), tempfile.TemporaryDirectory() as temp:
                fixture = PeerFixture(Path(temp), optional=True, present=present)
                inputs = {'package.json': fixture.manifest, 'package-lock.json': fixture.lock}
                with patch('security_review._snapshot', return_value=inputs), \
                     patch('security_review.fetch_advisories', side_effect=advisory) as advisories, \
                     patch('security_review.fetch_npm_execution_review', return_value={'install_hooks': [], 'has_bin': False, 'gypfile': False}) as metadata:
                    with self.assertRaises(ReviewRejected): require_clean_review(fixture.project, npm_runtime_caret=True)
                    advisories.assert_not_called(); metadata.assert_not_called()
                    report = require_clean_review(fixture.project, npm_runtime_caret=True, npm_runtime_peers=True)
                    self.assertEqual(report['npm_requirement_profile'], 'stable-runtime-caret-peers-v1')
                    selected = {'fixture-parent', 'fixture-leaf'} if present else {'fixture-parent'}
                    self.assertEqual({call.args[1] for call in advisories.call_args_list}, selected)
                    self.assertEqual({call.args[0] for call in metadata.call_args_list}, selected)
                    self.assertEqual(report['dependency_review'], 'complete')


    def test_security_rejects_bad_flags_and_invalid_peer_graph_before_sources(self):
        with tempfile.TemporaryDirectory() as temp:
            fixture = PeerFixture(Path(temp), present=False)
            inputs = {'package.json': fixture.manifest, 'package-lock.json': fixture.lock}
            with patch('security_review._snapshot', return_value=inputs), \
                 patch('security_review.fetch_advisories') as advisories, \
                 patch('security_review.fetch_npm_execution_review') as metadata:
                for caret, peers in ((False, True), (True, 1), (None, True), (True, True)):
                    with self.subTest(caret=caret, peers=peers), self.assertRaises(ReviewRejected):
                        require_clean_review(fixture.project, npm_runtime_caret=caret, npm_runtime_peers=peers)
                advisories.assert_not_called(); metadata.assert_not_called()


class NativeTests(unittest.TestCase):
    def test_real_offline_peers_repeated(self):
        self.assertIsNotNone(shutil.which('npm'), 'Physical preinstalled npm required')
        for mode, optional, present in (('required-present', False, True), ('optional-present', True, True), ('optional-absent', True, False)):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as temp:
                fixture = PeerFixture(Path(temp), optional, present)
                reports = []
                original = {name: (fixture.project / name).read_bytes() for name in (fixture.manifest_name, fixture.lock_name)}
                for attempt in ('first', 'repeat'):
                    destination = Path(temp) / attempt
                    metadata, artifacts = fixture.seams()
                    with metadata as fetched, artifacts, patch.dict(os.environ, {'NODE_OPTIONS': '--require=/invalid', 'NPM_CONFIG_OFFLINE': 'false', 'NPM_CONFIG_IGNORE_SCRIPTS': 'false'}):
                        import dependency_install
                        captured = io.StringIO()
                        argv = ['dependency_install.py', 'npm', '--project', str(fixture.project),
                                '--output', str(destination), '--manifest-sha256', hashlib.sha256(fixture.manifest).hexdigest(),
                                '--lock-sha256', hashlib.sha256(fixture.lock).hexdigest(),
                                '--npm-runtime-caret', '--npm-runtime-peers']
                        with patch.object(sys, 'argv', argv), redirect_stdout(captured):
                            status = dependency_install.main()
                        self.assertEqual(status, 0, 'Production CLI rejected supported peer fixture')
                        report = json.loads(captured.getvalue())
                    reports.append(report)
                    self.assertEqual(report['npm_requirement_profile'], 'stable-runtime-caret-peers-v1')
                    self.assertEqual((destination / 'package-lock.json').read_bytes(), original[fixture.lock_name])
                    selected = ('fixture-parent', 'fixture-leaf') if present else ('fixture-parent',)
                    self.assertEqual({call.args[1] for call in fetched.call_args_list}, set(selected))
                    for package in selected:
                        self.assertEqual((destination / 'node_modules' / package / 'payload.txt').read_bytes(), fixture.payload)
                    if not present: self.assertFalse((destination / 'node_modules/fixture-leaf').exists())
                    self.assertFalse(list(destination.rglob('EXECUTED')))
                self.assertEqual([a['sha256'] for a in reports[0]['artifacts']], [a['sha256'] for a in reports[1]['artifacts']])
                for name, body in original.items(): self.assertEqual((fixture.project / name).read_bytes(), body)
                print('PEER OFFLINE NATIVE PASS:', mode, json.dumps(reports[-1], sort_keys=True))


def load_tests(loader, tests, pattern):
    return loader.loadTestsFromTestCase(BoundaryTests)


if __name__ == '__main__':
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(NativeTests)).wasSuccessful())
