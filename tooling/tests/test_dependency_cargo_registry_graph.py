"""Synthetic two-response Cargo metadata; never an install approval."""
from dataclasses import replace
from datetime import datetime, timezone
from email.message import Message
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch
from urllib.error import URLError
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dependency_registry import RegistryRejected, fetch_cargo_declared_package
from dependency_binding import BindingRejected, inspect_cargo_registry_graph

NOW=datetime(2026,12,3,tzinfo=timezone.utc)
BASE='https://crates.io/api/v1/crates/alpha/1.0.0'


def row(**changes):
    value=dict(id=7,version_id=42,crate_id='beta',req='=1.0.0',kind='normal',
               optional=False,default_features=True,features=[],target=None,downloads=0)
    value.update(changes);return value


def lookup(rows=None, version_changes=None, response_changes=None, clock=None, name='alpha',
           dependency_status=200, dependency_url=None, dependency_error=None, opener=None):
    version=dict(id=42,crate=name,num='1.0.0',created_at='2026-12-01T00:00:00Z',
                 yanked=False,checksum='a'*64,features={})
    version.update(version_changes or {})
    deps=dict(dependencies=[row()] if rows is None else rows)
    deps.update(response_changes or {})
    responses=[]
    base='https://crates.io/api/v1/crates/'+name+'/1.0.0'
    for url,body in [(base,dict(version=version)),(base+'/dependencies',deps)]:
        response=io.BytesIO(json.dumps(body).encode());response.status=200
        response.geturl=lambda url=url:url
        response.headers=Message();response.headers['Content-Type']='application/json'
        if url.endswith('/dependencies'):
            response.status=dependency_status
            if dependency_url is not None:response.geturl=lambda:dependency_url
        responses.append(response)
    if dependency_error is not None:responses[1]=dependency_error
    opener=opener if opener is not None else Mock()
    opener.open.side_effect=responses
    with patch('dependency_registry.build_opener',return_value=opener):
        evidence=fetch_cargo_declared_package(name,'1.0.0',clock=clock or (lambda:NOW))
    return evidence,opener


def inputs(alpha_edges=True):
    m=b'[package]\nname="root"\nversion="1.0.0"\n[dependencies]\nalpha="=1.0.0"\nbeta="=1.0.0"\n'
    lock='version=4\n[[package]]\nname="root"\nversion="1.0.0"\ndependencies=["alpha", "beta"]\n'
    for name in ['alpha','beta']:
        lock+='[[package]]\nname="'+name+'"\nversion="1.0.0"\nsource="registry+https://github.com/rust-lang/crates.io-index"\nchecksum="'+'a'*64+'"\n'
        if name=='alpha' and alpha_edges:lock+='dependencies=["beta"]\n'
    return m,lock.encode()


class CargoRegistryGraphTests(unittest.TestCase):
    def test_two_canonical_responses_bind_version_id_and_exact_edges(self):
        evidence,opener=lookup()
        self.assertEqual(evidence.dependencies,(('beta','1.0.0'),))
        self.assertEqual(evidence.version_id,42)
        self.assertEqual(evidence.dependency_endpoint,BASE+'/dependencies')
        self.assertEqual(evidence.dependencies_retrieved_at,NOW)
        self.assertEqual(evidence.declaration.artifact.integrity,'a'*64)
        self.assertEqual([x.args[0].full_url for x in opener.open.call_args_list],[BASE,BASE+'/dependencies'])

    def test_graph_combines_registry_evidence_and_input_hashes(self):
        calls=[]
        def fetch(ecosystem,name,version):
            calls.append((ecosystem,name,version))
            return lookup(rows=[row()] if name=='alpha' else [],name=name)[0]
        result=inspect_cargo_registry_graph(*inputs(),lookup=fetch)
        self.assertEqual(len(result.registry.entries),2)
        self.assertEqual(result.graph.inventory,result.registry.inventory)
        self.assertEqual(calls,[('cargo','alpha','1.0.0'),('cargo','beta','1.0.0')])

    def test_bad_version_ids_features_and_dependency_rows_reject(self):
        for fields in [dict(id=True),dict(id=0),dict(id=None),dict(features=None),dict(features={'default':[]})]:
            with self.subTest(fields=fields),self.assertRaises(RegistryRejected):lookup(version_changes=fields)
        variants=[dict(version_id=43),dict(version_id=True),dict(id=0),dict(id=True),
                  dict(req='^1'),dict(req='=1.0.0, <2'),dict(crate_id='../secret'),
                  dict(optional=True),dict(default_features=False),dict(features=['derive']),
                  dict(target='cfg(unix)'),dict(kind='unknown'),dict(downloads=True),dict(downloads=-1)]
        for changes in variants:
            with self.subTest(changes=changes),self.assertRaises(RegistryRejected):lookup([row(**changes)])
        for rows in [[None],[dict(id=7)],[row(registry='https://secret.invalid')]]:
            with self.subTest(rows=rows),self.assertRaises(RegistryRejected):lookup(rows)
        with self.assertRaises(RegistryRejected):lookup(response_changes={'meta':{'next_page':2}})

    def test_duplicates_reject_and_different_kinds_collapse_same_pin(self):
        for rows in [[row(),row(id=8)], [row(),row(crate_id='other')]]:
            with self.subTest(rows=rows),self.assertRaises(RegistryRejected):lookup(rows)
        evidence,_=lookup([row(),row(id=8,kind='build'),row(id=9,kind='dev')])
        self.assertEqual(evidence.dependencies,(('beta','1.0.0'),))
        self.assertEqual(lookup([])[0].dependencies,())

    def test_backward_or_naive_dependency_retrieval_clock_rejects(self):
        for end in [datetime(2026,12,2,tzinfo=timezone.utc),datetime(2026,12,3)]:
            instants=iter([NOW,NOW,end])
            with self.subTest(end=end),self.assertRaises(RegistryRejected):lookup(clock=lambda:next(instants))

    def test_omitted_extra_and_wrong_version_edges_reject(self):
        for locked,rows in [(False,[row()]),(True,[]),(True,[row(req='=2.0.0')])]:
            with self.subTest(locked=locked,rows=rows):
                def fetch(ecosystem,name,version):
                    return lookup(rows if name=='alpha' else [],name=name)[0]
                with self.assertRaises(BindingRejected):inspect_cargo_registry_graph(*inputs(locked),lookup=fetch)

    def test_local_rejection_precedes_lookup_and_failures_are_sanitized(self):
        fetch=Mock();m,l=inputs()
        with self.assertRaises(BindingRejected):inspect_cargo_registry_graph(m.replace(b'=1.0.0',b'^1.0.0'),l,lookup=fetch)
        fetch.assert_not_called()
        def broken(*args):raise RegistryRejected('secret.invalid/token')
        with self.assertRaises(BindingRejected) as result:inspect_cargo_registry_graph(m,l,lookup=broken)
        self.assertNotIn('secret',str(result.exception))
        with self.assertRaises(BindingRejected):inspect_cargo_registry_graph(m,l,lookup=17)

    def test_endpoint_clock_id_and_existing_identity_checks_reject(self):
        alpha,_=lookup();beta,_=lookup([],name='beta')
        variants=[replace(alpha,dependency_endpoint=BASE+'/wrong'),
                  replace(alpha,version_id=True),
                  replace(alpha,dependencies_retrieved_at=datetime(2026,12,2,tzinfo=timezone.utc)),
                  replace(alpha,dependencies=[]),
                  replace(alpha,declaration=replace(alpha.declaration,registry=replace(
                      alpha.declaration.registry,endpoint='https://secret.invalid'))),
                  replace(alpha,declaration=replace(alpha.declaration,artifact=replace(
                      alpha.declaration.artifact,integrity='b'*64))),object()]
        for candidate in variants:
            with self.subTest(candidate_type=type(candidate).__name__),self.assertRaises(BindingRejected):
                inspect_cargo_registry_graph(*inputs(),lookup=lambda e,n,v:candidate if n=='alpha' else beta)

    def test_default_lookup_uses_strict_cargo_client(self):
        alpha,_=lookup();beta,_=lookup([],name='beta')
        with patch('dependency_binding.fetch_cargo_declared_package',side_effect=[alpha,beta]) as fetch:
            self.assertEqual(len(inspect_cargo_registry_graph(*inputs()).registry.entries),2)
            self.assertEqual(fetch.call_args_list[0].args,('alpha','1.0.0'))
            self.assertEqual(fetch.call_count,2)

    def test_second_request_failure_or_redirect_rejects_without_partial_evidence(self):
        for changes in [dict(dependency_status=302),
                        dict(dependency_url='https://secret.invalid/token'),
                        dict(dependency_error=URLError('secret.invalid/token'))]:
            transport=Mock()
            with self.subTest(changes=list(changes)):
                with self.assertRaises(RegistryRejected) as result:lookup(opener=transport,**changes)
                self.assertNotIn('secret',str(result.exception))
                self.assertEqual(transport.open.call_count,2)

if __name__=='__main__':unittest.main()
