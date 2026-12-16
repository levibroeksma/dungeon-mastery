"""Declared npm structure uses synthetic bytes only, not an installer/resolver."""
import base64
from dataclasses import FrozenInstanceError
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_graph import GraphRejected, inspect_npm_edges
from dependency_locks import LockRejected, require_matching_inputs


def entry(name, version='1.0.0', **fields):
    return dict(version=version,
                resolved=f'https://registry.npmjs.org/{name}/-/{name.split("/")[-1]}-{version}.tgz',
                integrity='sha512-'+base64.b64encode(b'a'*64).decode(), **fields)


def inputs(extra=None, manifest_extra=None, root_extra=None):
    manifest=dict(name='root', version='1.0.0', dependencies={'alpha':'1.0.0'})
    manifest.update(manifest_extra or {})
    root=dict(manifest); root.update(root_extra or {})
    packages={'':root,'node_modules/alpha':entry('alpha', dependencies={'beta':'1.0.0'}),
              'node_modules/beta':entry('beta')}
    packages.update(extra or {})
    return json.dumps(manifest).encode(),json.dumps(dict(lockfileVersion=3,packages=packages)).encode()


class NpmGraphTests(unittest.TestCase):
    def test_hoisted_edges_and_exact_input_binding(self):
        m,l=inputs(); g=inspect_npm_edges(m,l)
        self.assertEqual(g.root, ('','root','1.0.0'))
        self.assertEqual(g.edges, (('','node_modules/alpha'),('node_modules/alpha','node_modules/beta')))
        self.assertEqual(g.nodes,(('','root','1.0.0'),('node_modules/alpha','alpha','1.0.0'),('node_modules/beta','beta','1.0.0')))
        require_matching_inputs(g.inventory,m,l)
        with self.assertRaises(LockRejected):require_matching_inputs(g.inventory,m,l+b' ')
        with self.assertRaises(FrozenInstanceError):g.edges=()

    def test_unreachable_lock_entry_rejects(self):
        with self.assertRaises(GraphRejected):
            inspect_npm_edges(*inputs(extra={'node_modules/orphan':entry('orphan')}))

    def test_unsupported_declarations_at_all_entry_points(self):
        for key in ['peerDependencies','peerDependenciesMeta','bundleDependencies',
                    'bundledDependencies','workspaces','overrides']:
            for where in ['manifest','root','package']:
                with self.subTest(key=key,where=where):
                    if where=='manifest':
                        m,l=inputs(); data=json.loads(m); data[key]={}; m=json.dumps(data).encode()
                    elif where=='root':m,l=inputs(root_extra={key:{}})
                    else:m,l=inputs(extra={'node_modules/beta':entry('beta',**{key:{}})})
                    if key == 'overrides' and where == 'package':
                        # Installed publisher overrides never alter selected edges.
                        self.assertEqual(inspect_npm_edges(m,l).edges, inspect_npm_edges(*inputs()).edges)
                    else:
                        with self.assertRaises(GraphRejected):inspect_npm_edges(m,l)

    def test_nested_versions_keep_locations_distinct(self):
        m,l=inputs(manifest_extra={'dependencies':{'alpha':'1.0.0','beta':'1.0.0'}},
                   extra={'node_modules/alpha':entry('alpha',dependencies={'beta':'2.0.0'}),
                          'node_modules/alpha/node_modules/beta':entry('beta','2.0.0')})
        g=inspect_npm_edges(m,l)
        self.assertIn(('node_modules/alpha','node_modules/alpha/node_modules/beta'),g.edges)
        self.assertIn(('','node_modules/beta'),g.edges)
        self.assertEqual(len(g.nodes),4)

    def test_nearest_mismatch_does_not_fall_back_to_hoisted_match(self):
        with self.assertRaises(GraphRejected):inspect_npm_edges(*inputs(
            extra={'node_modules/alpha/node_modules/beta':entry('beta','2.0.0')}))

    def test_scoped_package_and_ancestor_lookup(self):
        m,l=inputs(); manifest=json.loads(m);data=json.loads(l)
        manifest['dependencies']={'@team/alpha':'1.0.0'}
        data['packages']['']=manifest
        data['packages'].pop('node_modules/alpha')
        data['packages']['node_modules/@team/alpha']=entry('@team/alpha',dependencies={'beta':'1.0.0'})
        g=inspect_npm_edges(json.dumps(manifest).encode(),json.dumps(data).encode())
        self.assertIn(('node_modules/@team/alpha','node_modules/beta'),g.edges)
        m,l=inputs(extra={
            'node_modules/alpha':entry('alpha',dependencies={'child':'1.0.0','beta':'1.0.0'}),
            'node_modules/alpha/node_modules/child':entry('child',dependencies={'beta':'1.0.0'}),
            'node_modules/alpha/node_modules/beta':entry('beta')},
            manifest_extra={'devDependencies':{'beta':'1.0.0'}})
        self.assertIn(('node_modules/alpha/node_modules/child','node_modules/alpha/node_modules/beta'),
                      inspect_npm_edges(m,l).edges)

    def test_dev_optional_and_repeated_equal_pins(self):
        m,l=inputs(manifest_extra={'devDependencies':{'beta':'1.0.0'},
                                  'optionalDependencies':{'beta':'1.0.0'}})
        self.assertEqual(inspect_npm_edges(m,l).edges.count(('','node_modules/beta')),1)
        with self.assertRaises(GraphRejected):inspect_npm_edges(*inputs(
            manifest_extra={'optionalDependencies':{'alpha':'2.0.0'}}))

    def test_missing_range_and_conflicting_transitive_declarations_reject(self):
        for declarations in [{'missing':'1.0.0'},{'beta':'^1.0.0'},['beta'],{'beta':None},
                             {'alpha/node_modules/beta':'1.0.0'}]:
            with self.subTest(declarations=declarations),self.assertRaises(GraphRejected):
                inspect_npm_edges(*inputs(extra={'node_modules/alpha':entry('alpha',dependencies=declarations)}))
        with self.assertRaises(GraphRejected):inspect_npm_edges(*inputs(extra={
            'node_modules/alpha':entry('alpha',dependencies={'beta':'1.0.0'},optionalDependencies={'beta':'2.0.0'})}))
        with self.assertRaises(GraphRejected):inspect_npm_edges(*inputs(
            manifest_extra={'dependencies':{'alpha':'^1.0.0'}}))

    def test_root_only_cycle_and_missing_identity(self):
        m=json.dumps(dict(name='root',version='1.0.0')).encode()
        l=json.dumps(dict(lockfileVersion=3,packages={'':json.loads(m)})).encode()
        self.assertEqual(inspect_npm_edges(m,l).edges,())
        self.assertEqual(inspect_npm_edges(m,l).nodes,(('','root','1.0.0'),))
        g=inspect_npm_edges(*inputs(extra={'node_modules/beta':entry('beta',dependencies={'alpha':'1.0.0'})}))
        self.assertEqual(len(g.edges),3)
        with self.assertRaises(GraphRejected):inspect_npm_edges(b'{}',b'{"lockfileVersion":3,"packages":{"":{}}}')

    def test_input_failures_remain_typed_and_sanitized(self):
        m,l=inputs()
        for bad in [b'not json',l+b'x'*2100000,l.replace(b'"lockfileVersion": 3',b'"lockfileVersion": 2'),
                    l.replace(b'https://registry.npmjs.org',b'https://secret.invalid')]:
            with self.subTest(length=len(bad)):
                with self.assertRaises(GraphRejected) as result:inspect_npm_edges(m,bad)
                self.assertNotIn('secret.invalid',str(result.exception))
        with self.assertRaises(GraphRejected):inspect_npm_edges(None,l)

    def test_missing_optional_target_rejects_at_root_and_transitive(self):
        with self.assertRaises(GraphRejected):inspect_npm_edges(*inputs(
            manifest_extra={'optionalDependencies':{'missing':'1.0.0'}}))
        with self.assertRaises(GraphRejected):inspect_npm_edges(*inputs(extra={
            'node_modules/alpha':entry('alpha',dependencies={'beta':'1.0.0'},
                                       optionalDependencies={'missing':'1.0.0'})}))

    def test_nested_path_like_dependency_names_reject(self):
        for name in ['../beta','@team','@team/../beta','alpha/node_modules/beta']:
            with self.subTest(name=name),self.assertRaises(GraphRejected):
                inspect_npm_edges(*inputs(extra={
                    'node_modules/alpha':entry('alpha',dependencies={'child':'1.0.0'}),
                    'node_modules/alpha/node_modules/child':entry('child',dependencies={name:'1.0.0'}),
                    'node_modules/alpha/node_modules/beta':entry('beta')}))

if __name__=='__main__':unittest.main()
