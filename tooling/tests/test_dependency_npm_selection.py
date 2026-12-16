"""Root dev dependencies are selected; publishers' own dev tools are not."""
import base64
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_binding import BindingRejected, inspect_npm_registry_graph
from dependency_graph import GraphRejected, inspect_npm_edges, read_npm_exact_pins
from dependency_install import InstallRejected
from test_dependency_install import Fixture, archive, OLD, YOUNG


class SelectionFixture(Fixture):
    def __init__(self, base):
        super().__init__(base, 'npm')
        self.names = ('fixture-parent', 'fixture-leaf', 'fixture-tool', 'fixture-tool-child')
        root = json.loads(self.manifest)
        root['devDependencies'] = {'fixture-tool': '1.0.0'}
        lock = json.loads(self.lock); lock['packages'][''] = root
        publisher_dev = {'publisher-only': 'git+https://invalid.example/tools#main',
                         'fixture-leaf': '^99.0.0'}
        for name in self.names:
            dependencies = {'fixture-leaf': '1.0.0'} if name == 'fixture-parent' else (
                {'fixture-tool-child': '1.0.0'} if name == 'fixture-tool' else {})
            manifest = {'name': name, 'version': '1.0.0', 'dependencies': dependencies,
                        'devDependencies': publisher_dev,
                        'overrides': {'fixture-leaf': '99.0.0', 'fixture-tool-child': '99.0.0',
                                      'publisher-only': {'nested': '^99.0.0'}},
                        'scripts': {'install': 'node -e "require(\'fs\').writeFileSync(\'EXECUTED\',\'bad\')"'}}
            body = archive({'package.json': json.dumps(manifest).encode(), 'payload.txt': self.payload}, 'package')
            integrity = 'sha512-' + base64.b64encode(hashlib.sha512(body).digest()).decode()
            url = f'https://registry.npmjs.org/{name}/-/{name}-1.0.0.tgz'
            self.artifacts[url] = body
            self.documents['https://registry.npmjs.org/' + name] = {
                'name': name, 'versions': {'1.0.0': dict(manifest, dist={'tarball': url, 'integrity': integrity})},
                'time': {'1.0.0': OLD}}
            entry = {'version': '1.0.0', 'resolved': url, 'integrity': integrity,
                     'dependencies': dependencies, 'hasInstallScript': True}
            if name in ('fixture-tool', 'fixture-tool-child'): entry['dev'] = True
            # Installed lock-entry dev declarations also do not create selected edges.
            if name == 'fixture-parent':
                entry['devDependencies'] = publisher_dev
                entry['overrides'] = manifest['overrides']
            lock['packages']['node_modules/' + name] = entry
        self.manifest = json.dumps(root).encode(); self.lock = json.dumps(lock).encode()
        (self.project / self.manifest_name).write_bytes(self.manifest)
        (self.project / self.lock_name).write_bytes(self.lock)


class SelectionTests(unittest.TestCase):
    def test_publisher_override_object_cannot_replace_selected_runtime_pins(self):
        entry = {'dependencies': {'fixture-leaf': '1.0.0'},
                 'overrides': {'fixture-leaf': '99.0.0', 'other': {'nested': '^9.0.0'}}}
        self.assertEqual(read_npm_exact_pins(entry, include_dev=False), {'fixture-leaf': '1.0.0'})
        for overrides in ({}, entry['overrides']):
            with self.assertRaises(GraphRejected):
                read_npm_exact_pins({'overrides': overrides})

    def test_root_overrides_reject_before_lookup_download_or_native(self):
        for context in ('manifest', 'lock', 'both'):
            with self.subTest(context=context), tempfile.TemporaryDirectory() as temp:
                base = Path(temp); fixture = SelectionFixture(base)
                root = json.loads(fixture.manifest); lock = json.loads(fixture.lock)
                if context in ('manifest', 'both'): root['overrides'] = {}
                if context in ('lock', 'both'): lock['packages']['']['overrides'] = {}
                fixture.manifest = json.dumps(root).encode(); fixture.lock = json.dumps(lock).encode()
                (fixture.project / fixture.manifest_name).write_bytes(fixture.manifest)
                (fixture.project / fixture.lock_name).write_bytes(fixture.lock)
                fetch = Mock()
                with self.assertRaises(BindingRejected):
                    inspect_npm_registry_graph(fixture.manifest, fixture.lock, lookup=fetch)
                fetch.assert_not_called()
                metadata, artifacts = fixture.seams()
                with metadata as lookup, artifacts as download, patch('dependency_install.subprocess.run') as process:
                    with self.assertRaises(InstallRejected): fixture.install(base / 'result')
                    lookup.assert_not_called(); download.assert_not_called(); process.assert_not_called()

    def test_malformed_publisher_override_shape_rejects_all_boundaries(self):
        for malformed in (None, [], 'replacement', 7, {'': '1.0.0'}, {7: '1.0.0'}):
            with self.subTest(malformed=malformed), self.assertRaises(GraphRejected):
                read_npm_exact_pins({'overrides': malformed}, include_dev=False)
        for context in ('lock', 'registry', 'archive'):
            with self.subTest(context=context), tempfile.TemporaryDirectory() as temp:
                base = Path(temp); fixture = SelectionFixture(base)
                if context == 'lock':
                    lock = json.loads(fixture.lock)
                    lock['packages']['node_modules/fixture-parent']['overrides'] = []
                    fixture.lock = json.dumps(lock).encode()
                    (fixture.project / fixture.lock_name).write_bytes(fixture.lock)
                if context == 'registry':
                    fixture.documents['https://registry.npmjs.org/fixture-parent']['versions']['1.0.0']['overrides'] = []
                if context == 'archive':
                    manifest = dict(fixture.documents['https://registry.npmjs.org/fixture-parent']['versions']['1.0.0'])
                    manifest.pop('dist'); manifest['overrides'] = []
                    fixture.replace_archive('fixture-parent', archive({'package.json': json.dumps(manifest).encode()}, 'package'))
                metadata, artifacts = fixture.seams()
                with metadata, artifacts, patch('dependency_install.subprocess.run') as process:
                    with self.assertRaises(InstallRejected): fixture.install(base / 'result')
                    process.assert_not_called()

    def test_ignoring_publisher_overrides_does_not_enable_sibling_semantics(self):
        for field in ('peerDependencies', 'peerDependenciesMeta', 'bundleDependencies',
                      'bundledDependencies', 'workspaces'):
            with self.subTest(field=field), self.assertRaises(GraphRejected):
                read_npm_exact_pins({'overrides': {}, field: {}}, include_dev=False)

    def test_graph_registry_and_installed_lock_ignore_publisher_dev_tools(self):
        with tempfile.TemporaryDirectory() as temp:
            fixture = SelectionFixture(Path(temp)); fetch = Mock(side_effect=fixture.lookup)
            result = inspect_npm_registry_graph(fixture.manifest, fixture.lock, lookup=fetch)
            self.assertEqual(len(result.graph.nodes), 5)
            self.assertEqual(set(result.graph.edges), {('', 'node_modules/fixture-parent'),
                ('', 'node_modules/fixture-tool'), ('node_modules/fixture-parent', 'node_modules/fixture-leaf'),
                ('node_modules/fixture-tool', 'node_modules/fixture-tool-child')})
            self.assertEqual({call.args[1] for call in fetch.call_args_list}, set(fixture.names))

    def test_missing_young_or_mismatched_selected_dev_chain_stops_before_native(self):
        for mutation in ('missing-root-dev', 'young-root-dev', 'missing-dev-child', 'young-dev-child', 'dev-edge', 'root-range'):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as temp:
                base = Path(temp); fixture = SelectionFixture(base)
                key = 'fixture-tool-child' if mutation.endswith('child') else 'fixture-tool'
                endpoint = 'https://registry.npmjs.org/' + key
                if mutation.startswith('missing'): del fixture.documents[endpoint]
                if mutation.startswith('young'): fixture.documents[endpoint]['time']['1.0.0'] = YOUNG
                if mutation == 'dev-edge': fixture.documents[endpoint]['versions']['1.0.0']['dependencies'] = {}
                if mutation == 'root-range':
                    root = json.loads(fixture.manifest); root['devDependencies']['fixture-tool'] = '^1.0.0'
                    lock = json.loads(fixture.lock); lock['packages'][''] = root
                    fixture.manifest = json.dumps(root).encode(); fixture.lock = json.dumps(lock).encode()
                    (fixture.project / fixture.manifest_name).write_bytes(fixture.manifest)
                    (fixture.project / fixture.lock_name).write_bytes(fixture.lock)
                metadata, artifacts = fixture.seams()
                with metadata, artifacts as download, patch('dependency_install.subprocess.run') as process:
                    with self.assertRaises(InstallRejected): fixture.install(base / 'result')
                    process.assert_not_called(); download.assert_not_called()

    def test_unreachable_publisher_tool_in_lock_still_rejects_before_lookup(self):
        with tempfile.TemporaryDirectory() as temp:
            fixture = SelectionFixture(Path(temp)); lock = json.loads(fixture.lock)
            lock['packages']['node_modules/publisher-only'] = {
                'version': '1.0.0', 'resolved': 'https://registry.npmjs.org/publisher-only/-/publisher-only-1.0.0.tgz',
                'integrity': 'sha512-' + base64.b64encode(b'a' * 64).decode()}
            fetch = Mock()
            with self.assertRaises(BindingRejected):
                inspect_npm_registry_graph(fixture.manifest, json.dumps(lock).encode(), lookup=fetch)
            fetch.assert_not_called()

    def test_ignored_dev_group_must_still_have_declaration_shape(self):
        for malformed in ([], {'tool': 7}, {'tool': ''}):
            with self.subTest(malformed=malformed), tempfile.TemporaryDirectory() as temp:
                fixture = SelectionFixture(Path(temp)); lock = json.loads(fixture.lock)
                lock['packages']['node_modules/fixture-parent']['devDependencies'] = malformed
                with self.assertRaises(GraphRejected): inspect_npm_edges(fixture.manifest, json.dumps(lock).encode())


class NativeSelectionTests(unittest.TestCase):
    def test_real_npm_includes_root_dev_and_ignores_publisher_dev_twice(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp); fixture = SelectionFixture(base)
            metadata, artifacts = fixture.seams()
            with metadata as lookup, artifacts as download, patch.dict('os.environ', {'NODE_ENV': 'production'}):
                reports = [fixture.install(base / name) for name in ('first', 'second')]
            self.assertEqual(reports[0]['artifacts'], reports[1]['artifacts'])
            self.assertEqual(reports[0]['npm_selection'], {'root_dev': True, 'installed_package_dev': False})
            self.assertEqual({call.args[1] for call in lookup.call_args_list}, set(fixture.names))
            self.assertEqual({call.args[0] for call in download.call_args_list}, set(fixture.artifacts))
            for name in ('first', 'second'):
                root = base / name
                self.assertEqual((root / fixture.lock_name).read_bytes(), fixture.lock)
                for package in fixture.names:
                    self.assertEqual((root / 'node_modules' / package / 'payload.txt').read_bytes(), fixture.payload)
                self.assertFalse((root / 'node_modules/publisher-only').exists())
                self.assertFalse(list(root.rglob('EXECUTED')))
            print('NPM SELECTION NATIVE PASS:', json.dumps(reports[0], sort_keys=True))


def load_tests(loader, tests, pattern):
    return loader.loadTestsFromTestCase(SelectionTests)


if __name__ == '__main__':
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(NativeSelectionTests)).wasSuccessful())
