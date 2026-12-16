"""Synthetic one-response npm graph comparison, no registry/artifact activity."""
from dataclasses import replace
from datetime import datetime, timezone
from email.message import Message
import base64
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dependency_binding import BindingRejected, inspect_npm_registry_graph
from dependency_registry import RegistryRejected, fetch_npm_declared_package, fetch_declared_artifact

NOW=datetime(2026,12,3,tzinfo=timezone.utc)
SRI='sha512-'+base64.b64encode(b'a'*64).decode()


def descriptor(name, version='1.0.0', **fields):
    return dict(name=name,version=version,
                dist=dict(tarball=f'https://registry.npmjs.org/{name}/-/{name.split("/")[-1]}-{version}.tgz',integrity=SRI),**fields)


def lookup(name, version='1.0.0', *, client=fetch_npm_declared_package, **fields):
    body=dict(name=name,versions={version:descriptor(name,version,**fields)},time={version:'2026-12-01T00:00:00Z'})
    response=io.BytesIO(json.dumps(body).encode())
    response.status=200;response.geturl=lambda:'https://registry.npmjs.org/'+name.replace('@','%40').replace('/','%2F')
    response.headers=Message();response.headers['Content-Type']='application/json'
    opener=Mock();opener.open.return_value=response
    with patch('dependency_registry.build_opener',return_value=opener):
        evidence=client(name,version,clock=lambda:NOW)
    return evidence,opener


def inputs(alpha_deps=None, duplicate=False):
    root=dict(name='root',version='1.0.0',dependencies={'alpha':'1.0.0','beta':'1.0.0'})
    def package(name, **fields):
        d=descriptor(name,**fields);d.update(resolved=d.pop('dist')['tarball'],integrity=SRI)
        return d
    packages={'':root,'node_modules/alpha':package('alpha',dependencies=alpha_deps or {}),
              'node_modules/beta':package('beta')}
    if duplicate:
        packages['node_modules/alpha/node_modules/beta']=package('beta')
        packages['node_modules/alpha']['dependencies']={'beta':'1.0.0'}
    return json.dumps(root).encode(),json.dumps(dict(lockfileVersion=3,packages=packages)).encode()


class NpmRegistryGraphTests(unittest.TestCase):
    def test_one_response_contains_artifact_age_and_dependency_pins(self):
        evidence,opener=lookup('alpha',dependencies={'beta':'1.0.0'})
        self.assertEqual(evidence.dependencies,(('beta','1.0.0'),))
        self.assertEqual(evidence.declaration.registry.metadata.package,'alpha')
        self.assertEqual(evidence.declaration.artifact.integrity,SRI)
        self.assertEqual(opener.open.call_count,1)

    def test_graph_and_registry_checks_combine_with_one_lookup_per_candidate(self):
        calls=[]
        def fetch(ecosystem,name,version):
            calls.append((ecosystem,name,version))
            return lookup(name,version,**({'dependencies':{'beta':'1.0.0'}} if name=='alpha' else {}))[0]
        result=inspect_npm_registry_graph(*inputs({'beta':'1.0.0'}),lookup=fetch)
        self.assertEqual(len(result.registry.entries),2)
        self.assertEqual(result.graph.inventory,result.registry.inventory)
        self.assertEqual(calls,[('npm','alpha','1.0.0'),('npm','beta','1.0.0')])

    def test_omitted_extra_and_wrong_version_registry_edges_reject(self):
        for locked,declared in [({}, {'beta':'1.0.0'}),({'beta':'1.0.0'}, {}),
                                ({'beta':'1.0.0'}, {'beta':'2.0.0'})]:
            with self.subTest(locked=locked,declared=declared):
                def fetch(ecosystem,name,version):
                    return lookup(name,version,**({'dependencies':declared} if name=='alpha' else {}))[0]
                with self.assertRaises(BindingRejected):
                    inspect_npm_registry_graph(*inputs(locked),lookup=fetch)

    def test_strict_metadata_declarations_and_old_artifact_api_compatibility(self):
        for fields in [dict(dependencies=['beta']),dict(dependencies={'beta':'^1'}),
                       dict(peerDependencies={}),dict(overrides=[]),
                       dict(dependencies={'beta':'1.0.0'},optionalDependencies={'beta':'2.0.0'})]:
            with self.subTest(fields=fields),self.assertRaises(RegistryRejected):lookup('alpha',**fields)
        selected,_=lookup('alpha',dependencies={'beta':'1.0.0'},overrides={'beta':'99.0.0'})
        self.assertEqual(selected.dependencies,(('beta','1.0.0'),))
        old=lambda name,version,**kw:fetch_declared_artifact('npm',name,version,**kw)
        evidence,_=lookup('alpha',client=old,dependencies={'beta':'^1'})
        self.assertEqual(evidence.registry.metadata.package,'alpha')
        evidence,_=lookup('alpha',devDependencies={'beta':'1.0.0'},optionalDependencies={'beta':'1.0.0'})
        self.assertEqual(evidence.dependencies,(('beta','1.0.0'),))

    def test_all_duplicate_locations_compare_after_one_lookup_per_candidate(self):
        calls=[]
        def fetch(ecosystem,name,version):
            calls.append(name)
            return lookup(name,version,**({'dependencies':{'beta':'1.0.0'}} if name=='alpha' else {}))[0]
        result=inspect_npm_registry_graph(*inputs(duplicate=True),lookup=fetch)
        self.assertEqual(calls,['alpha','beta'])
        self.assertEqual(len(result.registry.entries),3)
        m,l=inputs(duplicate=True);data=json.loads(l)
        data['packages']['node_modules/alpha/node_modules/beta']['dependencies']={'alpha':'1.0.0'}
        with self.assertRaises(BindingRejected):
            inspect_npm_registry_graph(m,json.dumps(data).encode(),lookup=fetch)

    def test_invalid_local_graph_blocks_lookup(self):
        fetch=Mock()
        m,l=inputs();data=json.loads(l)
        data['packages']['node_modules/alpha']['dependencies']={'missing':'1.0.0'}
        with self.assertRaises(BindingRejected):
            inspect_npm_registry_graph(m,json.dumps(data).encode(),lookup=fetch)
        fetch.assert_not_called()
        with self.assertRaises(BindingRejected):inspect_npm_registry_graph(m,l,lookup=7)

    def test_existing_identity_clock_integrity_and_age_checks_still_apply(self):
        alpha,_=lookup('alpha');beta,_=lookup('beta')
        declaration=alpha.declaration
        variants=[replace(alpha,declaration=replace(declaration,registry=replace(
                       declaration.registry,endpoint='https://evil.invalid'))),
                  replace(alpha,declaration=replace(declaration,artifact=replace(
                       declaration.artifact,integrity='sha512-bad'))),
                  replace(alpha,declaration=replace(declaration,registry=replace(
                       declaration.registry,metadata=replace(declaration.registry.metadata,
                       published_at=NOW)))),
                  replace(alpha,declaration=replace(declaration,registry=replace(
                       declaration.registry,metadata=replace(declaration.registry.metadata,
                       checked_at=datetime(2026,12,4,tzinfo=timezone.utc))))),
                  replace(alpha,dependencies=[]),object()]
        for record in variants:
            with self.subTest(record_type=type(record).__name__),self.assertRaises(BindingRejected):
                inspect_npm_registry_graph(*inputs(),lookup=lambda e,n,v:record if n=='alpha' else beta)

    def test_lookup_failure_is_sanitized_and_default_uses_strict_package_client(self):
        def broken(*args):raise RegistryRejected('secret.invalid/token')
        with self.assertRaises(BindingRejected) as result:inspect_npm_registry_graph(*inputs(),lookup=broken)
        self.assertNotIn('secret',str(result.exception))
        alpha,_=lookup('alpha');beta,_=lookup('beta')
        with patch('dependency_binding.fetch_npm_declared_package',side_effect=[alpha,beta]) as fetch:
            self.assertEqual(len(inspect_npm_registry_graph(*inputs()).registry.entries),2)
            self.assertEqual(fetch.call_args_list[0].args,('alpha','1.0.0'))
            self.assertEqual(fetch.call_count,2)

    def test_scoped_one_response_client(self):
        evidence,opener=lookup('@team/alpha',dependencies={'beta':'1.0.0'})
        self.assertEqual(evidence.declaration.registry.endpoint,'https://registry.npmjs.org/%40team%2Falpha')
        self.assertEqual(evidence.declaration.artifact.source,'https://registry.npmjs.org/@team/alpha/-/alpha-1.0.0.tgz')
        self.assertEqual(evidence.dependencies,(('beta','1.0.0'),))
        self.assertEqual(opener.open.call_count,1)

    def test_distinct_versions_are_queried_and_checked_separately(self):
        m,l=inputs(duplicate=True);data=json.loads(l)
        data['packages']['node_modules/alpha']['dependencies']={'beta':'2.0.0'}
        target=data['packages']['node_modules/alpha/node_modules/beta']
        target['version']='2.0.0'
        target['resolved']='https://registry.npmjs.org/beta/-/beta-2.0.0.tgz'
        calls=[]
        def fetch(ecosystem,name,version):
            calls.append((name,version))
            return lookup(name,version,**({'dependencies':{'beta':'2.0.0'}} if name=='alpha' else {}))[0]
        result=inspect_npm_registry_graph(m,json.dumps(data).encode(),lookup=fetch)
        self.assertEqual(len(result.registry.entries),3)
        self.assertCountEqual(calls,[('alpha','1.0.0'),('beta','1.0.0'),('beta','2.0.0')])

if __name__=='__main__':unittest.main()
