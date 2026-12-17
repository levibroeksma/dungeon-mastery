"""Synthetic caret declarations exercise the public locked install boundary."""
import base64
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_binding import inspect_npm_registry_graph
from dependency_install import InstallRejected, install_locked
from dependency_registry import fetch_npm_declared_package
from test_dependency_install import Fixture, archive, NOW, YOUNG


class CaretFixture(Fixture):
    def __init__(self, base, requirement='^1.0.0'):
        super().__init__(base, 'npm')
        self.requirement(requirement)

    def record(self, name='fixture-parent'):
        return self.documents['https://registry.npmjs.org/' + name]['versions']['1.0.0']

    def lock_update(self, change):
        data = json.loads(self.lock); change(data)
        self.lock = json.dumps(data).encode(); (self.project / self.lock_name).write_bytes(self.lock)

    def archive_requirement(self, requirement):
        manifest = {key: value for key, value in self.record().items() if key != 'dist'}
        manifest['dependencies'] = {'fixture-leaf': requirement}
        self.replace_archive('fixture-parent', archive({
            'package.json': json.dumps(manifest).encode(), 'payload.txt': self.payload}, 'package'))

    def requirement(self, value):
        self.record()['dependencies'] = {'fixture-leaf': value}
        self.lock_update(lambda data: data['packages']['node_modules/fixture-parent'].update(
            dependencies={'fixture-leaf': value}))
        self.archive_requirement(value)

    def leaf_version(self, version):
        endpoint = 'https://registry.npmjs.org/fixture-leaf'
        document = self.documents[endpoint]
        old = dict(document['versions']['1.0.0']); old_dist = old.pop('dist')
        published = document['time']['1.0.0']; old['version'] = version
        body = archive({'package.json': json.dumps(old).encode(), 'payload.txt': self.payload}, 'package')
        url = f'https://registry.npmjs.org/fixture-leaf/-/fixture-leaf-{version}.tgz'
        integrity = 'sha512-' + base64.b64encode(hashlib.sha512(body).digest()).decode()
        document['versions'] = {version: dict(old, dist={'tarball': url, 'integrity': integrity})}
        document['time'] = {version: published}
        self.artifacts.pop(old_dist['tarball']); self.artifacts[url] = body
        self.lock_update(lambda data: data['packages']['node_modules/fixture-leaf'].update(
            version=version, resolved=url, integrity=integrity))

    def root_caret(self):
        root = json.loads(self.manifest); root['dependencies']['fixture-parent'] = '^1.0.0'
        self.manifest = json.dumps(root).encode(); (self.project / self.manifest_name).write_bytes(self.manifest)
        self.lock_update(lambda data: data['packages'].update({'': root}))

    def root_dev(self):
        root = json.loads(self.manifest); root['devDependencies'] = root.pop('dependencies')
        self.manifest = json.dumps(root).encode(); (self.project / self.manifest_name).write_bytes(self.manifest)
        def change(data):
            data['packages'][''] = root
            for name, entry in data['packages'].items():
                if name: entry['dev'] = True
        self.lock_update(change)

    def lookup(self, ecosystem, name, version, *, npm_runtime_caret=False):
        if ecosystem != 'npm': raise AssertionError('Only synthetic npm source allowed')
        with patch('dependency_registry._read_document', side_effect=lambda url: self.documents[url]):
            return fetch_npm_declared_package(name, version, clock=lambda: NOW,
                                              runtime_caret=npm_runtime_caret)

    def install(self, destination, *, caret=True, ecosystem='npm'):
        return install_locked(ecosystem, self.project, destination,
                              manifest_sha256=hashlib.sha256(self.manifest).hexdigest(),
                              lock_sha256=hashlib.sha256(self.lock).hexdigest(), npm_runtime_caret=caret)


class BoundaryTests(unittest.TestCase):
    def reject(self, fixture, destination, *, before_lookup=False, before_download=False, **options):
        metadata, artifacts = fixture.seams()
        with metadata as lookup, artifacts as downloaded, patch('dependency_install.subprocess.run') as process:
            with self.assertRaises(InstallRejected): fixture.install(destination, **options)
            process.assert_not_called()
            if before_lookup: lookup.assert_not_called()
            if before_download: downloaded.assert_not_called()
        self.assertFalse(destination.exists())

    def test_default_mode_and_root_carets_still_reject_before_lookup(self):
        for case in ('default', 'root'):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                base = Path(temp); fixture = CaretFixture(base)
                if case == 'root': fixture.root_caret()
                self.reject(fixture, base / 'result', before_lookup=True,
                            before_download=True, caret=(case == 'root'))

    def test_wrong_interval_and_unsupported_requirements_reject_before_lookup(self):
        for requirement in ('^1.1.0', '^2.0.0', '^1', '~1.0.0', '1.x', '^1.0.0-beta.1',
                            '1.0.0 || 2.0.0', 'https://example.invalid/pkg'):
            with self.subTest(requirement=requirement), tempfile.TemporaryDirectory() as temp:
                base = Path(temp); fixture = CaretFixture(base, requirement)
                self.reject(fixture, base / 'result', before_lookup=True, before_download=True)

    def test_zero_major_upper_bound_and_prerelease_candidates_reject_before_lookup(self):
        for requirement, version in (('^0.30.21', '0.31.0'), ('^1.0.0', '1.0.1-beta.1')):
            with self.subTest(requirement=requirement, version=version), tempfile.TemporaryDirectory() as temp:
                base = Path(temp); fixture = CaretFixture(base, requirement); fixture.leaf_version(version)
                self.reject(fixture, base / 'result', before_lookup=True, before_download=True)

    def test_duplicate_parent_locations_keep_raw_declarations_with_distinct_candidates(self):
        # Declaration proof only: no artifact bytes are fetched for this four-node graph.
        with tempfile.TemporaryDirectory() as temp:
            fixture = CaretFixture(Path(temp))
            fixture.record('fixture-leaf')['dependencies'] = {'fixture-parent': '1.0.0'}
            leaf_document = fixture.documents['https://registry.npmjs.org/fixture-leaf']
            alternate = dict(fixture.record('fixture-leaf'), version='1.2.0', dependencies={})
            alternate['dist'] = dict(alternate['dist'], tarball='https://registry.npmjs.org/fixture-leaf/-/fixture-leaf-1.2.0.tgz')
            leaf_document['versions']['1.2.0'] = alternate
            leaf_document['time']['1.2.0'] = leaf_document['time']['1.0.0']
            parent_path = 'node_modules/fixture-leaf/node_modules/fixture-parent'
            child_path = parent_path + '/node_modules/fixture-leaf'
            def change(data):
                data['packages']['node_modules/fixture-leaf']['dependencies'] = {'fixture-parent': '1.0.0'}
                data['packages'][parent_path] = dict(data['packages']['node_modules/fixture-parent'])
                data['packages'][child_path] = dict(data['packages']['node_modules/fixture-leaf'],
                    version='1.2.0', dependencies={}, resolved=alternate['dist']['tarball'])
            fixture.lock_update(change)
            result = inspect_npm_registry_graph(fixture.manifest, fixture.lock,
                                                lookup=fixture.lookup, runtime_caret=True)
            declarations = dict(result.graph.declarations)
            self.assertEqual(declarations['node_modules/fixture-parent'], declarations[parent_path])
            self.assertIn(('node_modules/fixture-parent', 'node_modules/fixture-leaf'), result.graph.edges)
            self.assertIn((parent_path, child_path), result.graph.edges)
            self.assertEqual(len(result.registry.entries), 4)

    def test_registry_requires_identical_declarations_not_overlapping_intervals(self):
        for local, registry in (('^1.0.0', '1.0.0'), ('1.0.0', '^1.0.0')):
            with self.subTest(local=local, registry=registry), tempfile.TemporaryDirectory() as temp:
                base = Path(temp); fixture = CaretFixture(base, local)
                fixture.record()['dependencies'] = {'fixture-leaf': registry}
                self.reject(fixture, base / 'result', before_download=True)

    def test_verified_archive_cannot_change_declaration(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp); fixture = CaretFixture(base)
            fixture.archive_requirement('1.0.0')  # Update correct SRI, but not lock/registry requirements.
            self.reject(fixture, base / 'result')

    def test_nearest_shadow_and_orphan_entries_reject_before_lookup(self):
        for case in ('nearest', 'orphan'):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                base = Path(temp); fixture = CaretFixture(base)
                def change(data):
                    entry = dict(data['packages']['node_modules/fixture-leaf'])
                    if case == 'nearest':
                        entry.update(version='2.0.0', resolved='https://registry.npmjs.org/fixture-leaf/-/fixture-leaf-2.0.0.tgz')
                        data['packages']['node_modules/fixture-parent/node_modules/fixture-leaf'] = entry
                    else:
                        data['packages']['node_modules/fixture-leaf/node_modules/fixture-leaf'] = entry
                fixture.lock_update(change)
                self.reject(fixture, base / 'result', before_lookup=True, before_download=True)

    def test_optional_peer_workspace_and_root_overrides_remain_blocked(self):
        for field in ('optionalDependencies', 'peerDependencies', 'workspaces', 'root-overrides'):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as temp:
                base = Path(temp); fixture = CaretFixture(base)
                def change(data):
                    if field == 'root-overrides': data['packages']['']['overrides'] = {}
                    else: data['packages']['node_modules/fixture-parent'][field] = {'fixture-leaf': '1.0.0'}
                fixture.lock_update(change)
                self.reject(fixture, base / 'result', before_lookup=True, before_download=True)

    def test_missing_young_changed_inputs_and_tampered_bytes_stop_before_native(self):
        for case in ('missing', 'young', 'manifest', 'lock', 'bytes'):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                base = Path(temp); fixture = CaretFixture(base)
                if case == 'missing': fixture.documents.clear()
                if case == 'young': fixture.documents['https://registry.npmjs.org/fixture-leaf']['time']['1.0.0'] = YOUNG
                if case in ('manifest', 'lock'):
                    path = fixture.project / (fixture.manifest_name if case == 'manifest' else fixture.lock_name)
                    path.write_bytes(path.read_bytes() + b' ')
                if case == 'bytes':
                    url = next(iter(fixture.artifacts)); fixture.artifacts[url] += b'corrupt'
                self.reject(fixture, base / 'result', before_download=(case != 'bytes'),
                            before_lookup=(case in ('manifest', 'lock')))

    def test_flag_type_and_cargo_cross_mode_reject_before_lookup(self):
        for flag, ecosystem in ((1, 'npm'), (None, 'npm'), ('true', 'npm'), (True, 'cargo')):
            with self.subTest(flag=flag, ecosystem=ecosystem), tempfile.TemporaryDirectory() as temp:
                base = Path(temp); fixture = CaretFixture(base)
                self.reject(fixture, base / 'result', before_lookup=True, before_download=True,
                            caret=flag, ecosystem=ecosystem)


class NativeTests(unittest.TestCase):
    def test_real_offline_caret_graph_repeats_without_hook_execution(self):
        self.assertIsNotNone(shutil.which('npm'), 'Existing npm required; never install a fallback')
        cases = [('normal', '^1.0.0', '1.0.0'), ('dev', '^1.0.0', '1.0.0'),
                 ('above-minimum', '^1.0.0', '1.2.3'), ('zero-major', '^0.30.21', '0.30.99'),
                 ('exact-prerelease', '1.0.0-beta.1', '1.0.0-beta.1')]
        for scope, requirement, version in cases:
            with self.subTest(scope=scope), tempfile.TemporaryDirectory() as temp:
                base = Path(temp); fixture = CaretFixture(base, requirement)
                if version != '1.0.0': fixture.leaf_version(version)
                if scope == 'dev': fixture.root_dev()
                original = {name: (fixture.project / name).read_bytes()
                            for name in (fixture.manifest_name, fixture.lock_name)}
                reports = []
                for attempt in ('first', 'repeat'):
                    metadata, artifacts = fixture.seams(); destination = base / attempt
                    poison = {'NODE_ENV': 'production', 'NODE_OPTIONS': '--require=/invalid-preload',
                              'NPM_CONFIG_IGNORE_SCRIPTS': 'false', 'NPM_CONFIG_OFFLINE': 'false',
                              'GH_TOKEN': 'synthetic-not-a-credential'}
                    with metadata, artifacts, patch.dict(os.environ, poison): report = fixture.install(destination)
                    reports.append(report)
                    self.assertEqual(report['npm_requirement_profile'], 'stable-runtime-caret-v1')
                    self.assertEqual((destination / 'package-lock.json').read_bytes(), original[fixture.lock_name])
                    for package in ('fixture-parent', 'fixture-leaf'):
                        self.assertEqual((destination / 'node_modules' / package / 'payload.txt').read_bytes(), fixture.payload)
                    self.assertFalse(list(destination.rglob('EXECUTED')))
                self.assertEqual(reports[0]['manifest_sha256'], reports[1]['manifest_sha256'])
                self.assertEqual(reports[0]['lock_sha256'], reports[1]['lock_sha256'])
                self.assertEqual([a['sha256'] for a in reports[0]['artifacts']], [a['sha256'] for a in reports[1]['artifacts']])
                for name, body in original.items(): self.assertEqual((fixture.project / name).read_bytes(), body)
                print('CARET OFFLINE NATIVE PASS:', scope, json.dumps(reports[-1], sort_keys=True))


def load_tests(loader, tests, pattern):
    return loader.loadTestsFromTestCase(BoundaryTests)


if __name__ == '__main__':
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(NativeTests)).wasSuccessful())
