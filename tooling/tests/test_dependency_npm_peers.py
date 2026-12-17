"""Local peer declarations/providers only; never registry or installation proof."""
import base64
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_graph import GraphRejected, inspect_npm_edges
from dependency_npm_requirements import RequirementRejected, matches_peer_requirement
from dependency_install import InstallRejected, install_locked
from test_dependency_install import Fixture


def entry(name, version='1.0.0', **fields):
    return {'version': version,
            'resolved': f'https://registry.npmjs.org/{name}/-/{name.split("/")[-1]}-{version}.tgz',
            'integrity': 'sha512-' + base64.b64encode(bytes(64)).decode(), **fields}


def inputs(*, peers=None, meta=None, provider='6.0.3'):
    root = {'name': 'fixture-root', 'version': '1.0.0', 'dependencies': {'plugin': '1.0.0'}}
    packages = {'': root, 'node_modules/plugin': entry('plugin', peerDependencies=(
        {'typescript': '>=5.0.0'} if peers is None else peers))}
    if meta is not None: packages['node_modules/plugin']['peerDependenciesMeta'] = meta
    if provider is not None: packages['node_modules/typescript'] = entry('typescript', provider)
    return root, {'lockfileVersion': 3, 'packages': packages}


def check(root, lock, **options):
    return inspect_npm_edges(json.dumps(root).encode(), json.dumps(lock).encode(),
                             runtime_caret=True, runtime_peers=True, **options)


class PeerRequirementTests(unittest.TestCase):
    def test_exact_caret_wildcard_lower_and_major_upper_bounds(self):
        cases = [('6.0.3', '6.0.3', True), ('6.0.3', '6.0.4', False),
                 ('^0.30.21', '0.30.99', True), ('^0.30.21', '0.31.0', False),
                 ('*', '0.0.0', True), ('*', '999.999.999', True),
                 ('>=5.0.0', '4.99.99', False), ('>=5.0.0', '5.0.0', True),
                 ('>=5.0.0', '6.0.3', True), ('<7', '6.99.99', True),
                 ('<7', '7.0.0', False), ('<0', '0.0.0', False)]
        for requirement, selected, expected in cases:
            with self.subTest(requirement=requirement, selected=selected):
                self.assertIs(matches_peer_requirement(requirement, selected), expected)

    def test_unsupported_text_and_unstable_or_unsafe_candidates_reject(self):
        invalid = [None, True, {}, '', 'latest', '>=5', '>=5.0', '<7.0.0', '<07',
                   '<=7', '>5.0.0', '>=5.0.0 <7', '^5.0.0 || ^6.0.0', '~6.0.3',
                   'v6.0.3', ' 6.0.3', '6.0.3\n', '6.0.3-beta.1', '6.0.3+build',
                   'npm:typescript@6.0.3', 'file:../p', 'workspace:*', '9' * 257,
                   '9007199254740992.0.0', '<9007199254740992']
        for value in invalid:
            with self.subTest(value=value), self.assertRaises(RequirementRejected):
                matches_peer_requirement(value, '6.0.3')
        for value in ('6.0.3-beta.1', '6.0.3+build', '6', '9007199254740992.0.0', None):
            with self.subTest(candidate=value), self.assertRaises(RequirementRejected):
                matches_peer_requirement('*', value)
        self.assertTrue(matches_peer_requirement('>=9007199254740991.0.0', '9007199254740991.0.0'))


class PeerGraphTests(unittest.TestCase):
    def test_required_peer_is_reachable_and_raw_declaration_stays_separate(self):
        root, lock = inputs()
        graph = check(root, lock)
        edge = ('node_modules/plugin', 'node_modules/typescript')
        self.assertIn(edge, graph.edges); self.assertIn(edge, graph.peer_edges)
        self.assertEqual(dict(graph.peer_declarations)['node_modules/plugin'],
                         (('typescript', '>=5.0.0', False),))
        self.assertEqual(dict(graph.declarations)['node_modules/plugin'], ())
        self.assertEqual(len(graph.inventory.records), 2)

    def test_optional_absent_present_matching_and_present_wrong(self):
        for version in (None, '6.0.3', '7.0.0'):
            with self.subTest(version=version):
                root, lock = inputs(peers={'typescript': '<7'},
                                    meta={'typescript': {'optional': True}}, provider=version)
                if version == '7.0.0':
                    with self.assertRaises(GraphRejected): check(root, lock)
                else:
                    graph = check(root, lock)
                    self.assertEqual(len(graph.peer_edges), int(version is not None))
                    self.assertEqual(dict(graph.peer_declarations)['node_modules/plugin'],
                                     (('typescript', '<7', True),))

    def test_required_missing_or_wrong_provider_rejects(self):
        for version in (None, '4.9.9', '6.0.3-beta.1'):
            with self.subTest(version=version), self.assertRaises(GraphRejected): check(*inputs(provider=version))

    def test_default_caret_only_root_peers_and_wrong_flags_remain_blocked(self):
        root, lock = inputs()
        for flags in ({}, {'runtime_caret': True}, {'runtime_peers': True},
                      {'runtime_caret': True, 'runtime_peers': 1},
                      {'runtime_caret': 'true', 'runtime_peers': True}):
            with self.subTest(flags=flags), self.assertRaises(GraphRejected):
                inspect_npm_edges(json.dumps(root).encode(), json.dumps(lock).encode(), **flags)
        root['peerDependencies'] = {'typescript': '*'}
        lock['packages'][''] = root
        with self.assertRaises(GraphRejected): check(root, lock)

    def test_malformed_peer_maps_metadata_names_and_requirements_reject(self):
        cases = [('peerDependencies', []), ('peerDependencies', {'../escape': '*'}),
                 ('peerDependencies', {'@invalid': '*'}), ('peerDependencies', {'a' * 215: '*'}),
                 ('peerDependencies', {'missing': '^1'}),
                 ('peerDependenciesMeta', []), ('peerDependenciesMeta', {'unknown': {'optional': True}}),
                 ('peerDependenciesMeta', {'typescript': {'optional': 1}}),
                 ('peerDependenciesMeta', {'typescript': {}}),
                 ('peerDependenciesMeta', {'typescript': {'optional': True, 'other': False}})]
        for field, value in cases:
            with self.subTest(field=field, value=value):
                root, lock = inputs(); lock['packages']['node_modules/plugin'][field] = value
                with self.assertRaises(GraphRejected): check(root, lock)

    def test_own_nested_provider_rejects_even_with_valid_ancestor_and_optional(self):
        for optional in (False, True):
            root, lock = inputs(meta={'typescript': {'optional': optional}})
            lock['packages']['node_modules/plugin/node_modules/typescript'] = entry('typescript', '6.0.3')
            with self.subTest(optional=optional), self.assertRaises(GraphRejected): check(root, lock)

    def test_scoped_nested_and_duplicate_locations_use_their_own_containing_scope(self):
        root, lock = inputs(provider=None)
        root['dependencies'] = {'@scope/host': '1.0.0', 'plugin': '1.0.0'}
        lock['packages']['node_modules/typescript'] = entry('typescript', '6.0.3')
        lock['packages']['node_modules/@scope/host'] = entry('@scope/host', dependencies={'plugin': '1.0.0', 'typescript': '5.0.0'})
        nested = 'node_modules/@scope/host/node_modules/'
        lock['packages'][nested + 'typescript'] = entry('typescript', '5.0.0')
        lock['packages'][nested + 'plugin'] = entry('plugin', peerDependencies={'typescript': '>=5.0.0'})
        graph = check(root, lock)
        self.assertIn((nested + 'plugin', nested + 'typescript'), graph.peer_edges)
        self.assertIn(('node_modules/plugin', 'node_modules/typescript'), graph.peer_edges)
        lock['packages'][nested + 'typescript'] = entry('typescript', '4.0.0')
        # Host root requirement must also agree so the peer is the actual failing boundary.
        lock['packages']['node_modules/@scope/host']['dependencies']['typescript'] = '4.0.0'
        with self.assertRaises(GraphRejected): check(root, lock)

    def test_optional_meta_false_is_required_and_orphans_still_reject(self):
        root, lock = inputs(meta={'typescript': {'optional': False}}, provider=None)
        with self.assertRaises(GraphRejected): check(root, lock)
        root, lock = inputs(); lock['packages']['node_modules/unrelated'] = entry('unrelated')
        with self.assertRaises(GraphRejected): check(root, lock)

    def test_empty_peer_maps_are_explicit_and_never_relax_defaults(self):
        root, lock = inputs(peers={}, meta={}, provider=None)
        graph = check(root, lock)
        self.assertEqual(graph.peer_edges, ())
        self.assertEqual(dict(graph.peer_declarations)['node_modules/plugin'], ())
        with self.assertRaises(GraphRejected):
            inspect_npm_edges(json.dumps(root).encode(), json.dumps(lock).encode(), runtime_caret=True)

    def test_one_provider_must_satisfy_all_observed_constraint_forms(self):
        for version, accepted in (('4.9.9', False), ('5.0.0', True), ('6.0.3', True), ('7.0.0', False)):
            with self.subTest(version=version):
                root, lock = inputs(provider=version)
                root['dependencies'].update({'language-service': '1.0.0', 'framework': '1.0.0'})
                lock['packages']['node_modules/language-service'] = entry('language-service',
                    peerDependencies={'typescript': '<7'}, peerDependenciesMeta={'typescript': {'optional': True}})
                lock['packages']['node_modules/framework'] = entry('framework',
                    peerDependencies={'typescript': '*'}, peerDependenciesMeta={'typescript': {'optional': True}})
                if accepted: self.assertEqual(len(check(root, lock).peer_edges), 3)
                else:
                    with self.assertRaises(GraphRejected): check(root, lock)

    def test_scoped_provider_ancestor_fallback_and_deeper_shadowing(self):
        root, lock = inputs(provider=None)
        root['dependencies'] = {'host': '1.0.0'}
        del lock['packages']['node_modules/plugin']
        lock['packages']['node_modules/host'] = entry('host', dependencies={'middle': '1.0.0'})
        lock['packages']['node_modules/host/node_modules/middle'] = entry('middle', dependencies={'@scope/plugin': '1.0.0'})
        consumer = 'node_modules/host/node_modules/middle/node_modules/@scope/plugin'
        provider = 'node_modules/@scope/api'
        lock['packages'][consumer] = entry('@scope/plugin', peerDependencies={'@scope/api': '>=5.0.0'})
        lock['packages'][provider] = entry('@scope/api', '6.0.3')
        self.assertIn((consumer, provider), check(root, lock).peer_edges)
        lock['packages']['node_modules/host']['dependencies']['@scope/api'] = '4.0.0'
        lock['packages']['node_modules/host/node_modules/@scope/api'] = entry('@scope/api', '4.0.0')
        with self.assertRaises(GraphRejected): check(root, lock)

    def test_local_acceptance_does_not_open_the_full_install_gate(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp); fixture = Fixture(base, 'npm')
            lock = json.loads(fixture.lock)
            lock['packages']['node_modules/fixture-parent']['peerDependencies'] = {'fixture-leaf': '>=1.0.0'}
            fixture.lock = json.dumps(lock).encode(); (fixture.project / fixture.lock_name).write_bytes(fixture.lock)
            inspect_npm_edges(fixture.manifest, fixture.lock, runtime_caret=True, runtime_peers=True)
            with patch('dependency_install.fetch_package') as lookup, \
                 patch('dependency_install.download_artifact') as download, \
                 patch('dependency_install.subprocess.run') as process:
                with self.assertRaises(InstallRejected):
                    install_locked('npm', fixture.project, base / 'output',
                        manifest_sha256=hashlib.sha256(fixture.manifest).hexdigest(),
                        lock_sha256=hashlib.sha256(fixture.lock).hexdigest(), npm_runtime_caret=True)
                lookup.assert_not_called(); download.assert_not_called(); process.assert_not_called()
            self.assertFalse((base / 'output').exists())
            from security_review import ReviewRejected, review_project
            scanned = {'package.json': fixture.manifest, 'package-lock.json': fixture.lock}
            with patch('security_review._snapshot', return_value=scanned), \
                 patch('security_review.fetch_npm_execution_review') as execution, \
                 patch('security_review.fetch_advisories') as advisories:
                with self.assertRaises(ReviewRejected): review_project(fixture.project, npm_runtime_caret=True)
                execution.assert_not_called(); advisories.assert_not_called()


if __name__ == '__main__': unittest.main()
