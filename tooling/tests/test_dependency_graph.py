"""Synthetic Cargo declared edges, without resolver, registry or installation."""
from dataclasses import FrozenInstanceError
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_graph import GraphRejected, inspect_cargo_edges
from dependency_locks import require_matching_inputs, LockRejected


def inputs(root_refs=('alpha',), alpha_refs=('beta',), extra='', declaration='"=1.0.0"'):
    manifest = ('[package]\nname="root"\nversion="1.0.0"\n'
                '[dependencies]\nalpha=' + declaration + '\n').encode()
    def refs(values):
        return '[' + ','.join('"' + x + '"' for x in values) + ']'
    lock = ('version=4\n[[package]]\nname="root"\nversion="1.0.0"\ndependencies='
            + refs(root_refs) + '\n')
    for name, edges in [('alpha', alpha_refs), ('beta', ())]:
        lock += ('[[package]]\nname="' + name + '"\nversion="1.0.0"\n'
                 'source="registry+https://github.com/rust-lang/crates.io-index"\n'
                 'checksum="' + 'a'*64 + '"\ndependencies=' + refs(edges) + '\n')
    return manifest, (lock + extra).encode()


class CargoGraphTests(unittest.TestCase):
    def test_exact_pins_edges_and_input_binding(self):
        m,l=inputs(); g=inspect_cargo_edges(m,l)
        self.assertEqual(g.root, ('root','1.0.0'))
        self.assertEqual(g.edges, ((('alpha','1.0.0'),('beta','1.0.0')),
                                   (('root','1.0.0'),('alpha','1.0.0'))))
        self.assertEqual(len(g.nodes),3)
        require_matching_inputs(g.inventory,m,l)
        with self.assertRaises(LockRejected): require_matching_inputs(g.inventory,m+b'\n',l)
        with self.assertRaises(FrozenInstanceError): g.root=('other','1.0.0')

    def test_dev_and_build_exact_declarations(self):
        m,l=inputs()
        for scope in ['dev-dependencies','build-dependencies']:
            with self.subTest(scope=scope):
                self.assertEqual(len(inspect_cargo_edges(m.replace(b'[dependencies]', ('['+scope+']').encode()),l).edges),2)

    def test_missing_ambiguous_and_wrong_version_references(self):
        for refs in [('missing',),('alpha 2.0.0',),('alpha extra source',),('alpha 1.0.0 (registry+other)',)]:
            with self.subTest(refs=refs),self.assertRaises(GraphRejected):inspect_cargo_edges(*inputs(root_refs=refs))
        m,l=inputs()
        extra='[[package]]\nname="alpha"\nversion="2.0.0"\nsource="registry+https://github.com/rust-lang/crates.io-index"\nchecksum="'+'b'*64+'"\n'
        with self.assertRaises(GraphRejected):inspect_cargo_edges(m,l+extra.encode())

    def test_version_qualifier_resolves_duplicate_names(self):
        m,l=inputs(root_refs=('alpha 1.0.0',),alpha_refs=('alpha 2.0.0','beta'))
        extra='[[package]]\nname="alpha"\nversion="2.0.0"\nsource="registry+https://github.com/rust-lang/crates.io-index"\nchecksum="'+'b'*64+'"\n'
        self.assertEqual(len(inspect_cargo_edges(m,l+extra.encode()).nodes),4)

    def test_duplicate_edges_and_unreachable_entries_reject(self):
        for kwargs in [dict(alpha_refs=('beta','beta')),dict(alpha_refs=()),dict(root_refs=('alpha','alpha'))]:
            with self.subTest(kwargs=kwargs),self.assertRaises(GraphRejected):inspect_cargo_edges(*inputs(**kwargs))

    def test_root_pin_and_edge_sets_must_match(self):
        for declaration in ['"=2.0.0"','"1.0.0"','"^1"','"*"','"=1.0.0, <2"']:
            with self.subTest(declaration=declaration),self.assertRaises(GraphRejected):inspect_cargo_edges(*inputs(declaration=declaration))
        with self.assertRaises(GraphRejected):inspect_cargo_edges(*inputs(root_refs=('alpha','beta')))
        m,l=inputs()
        with self.assertRaises(GraphRejected):inspect_cargo_edges(m+b'beta="=1.0.0"\n',l)

    def test_unsupported_features_targets_options_and_sources(self):
        for declaration in ['{version="=1.0.0", optional=true}','{version="=1.0.0", features=[]}','{version="=1.0.0", path="."}']:
            with self.subTest(declaration=declaration),self.assertRaises(GraphRejected):inspect_cargo_edges(*inputs(declaration=declaration))
        m,l=inputs()
        for suffix in [b'\n[features]\n',b'\n[target]\n',b'\n[workspace]\n']:
            with self.subTest(suffix=suffix),self.assertRaises(GraphRejected):inspect_cargo_edges(m+suffix,l)
        self.assertEqual(len(inspect_cargo_edges(*inputs(declaration='{version="=1.0.0"}')).nodes),3)

    def test_root_only_graph_and_lock_v3(self):
        manifest=b'[package]\nname="root"\nversion="1.0.0"\n'
        lock=b'version=3\n[[package]]\nname="root"\nversion="1.0.0"\n'
        graph=inspect_cargo_edges(manifest,lock)
        self.assertEqual(graph.nodes,(('root','1.0.0'),))
        self.assertEqual(graph.edges,())
        m,l=inputs()
        self.assertEqual(len(inspect_cargo_edges(m,l.replace(b'version=4',b'version=3',1)).edges),2)

    def test_reachable_cycle_terminates_without_resolution_claim(self):
        m,l=inputs(alpha_refs=('beta','alpha'))
        self.assertEqual(len(inspect_cargo_edges(m,l).edges),3)

    def test_duplicate_graph_identity_with_different_source_rejects(self):
        m,l=inputs()
        extra=('[[package]]\nname="root"\nversion="1.0.0"\n'
               'source="registry+https://github.com/rust-lang/crates.io-index"\n'
               'checksum="'+'c'*64+'"\n')
        with self.assertRaises(GraphRejected):inspect_cargo_edges(m,l+extra.encode())

    def test_malformed_dependency_lists_and_inputs_are_typed(self):
        m,l=inputs()
        for bad in [l.replace(b'dependencies=["alpha"]',b'dependencies="alpha"'),l.replace(b'dependencies=["alpha"]',b'dependencies=[1]'),b'not toml',l+b'x'*2100000]:
            with self.subTest(length=len(bad)),self.assertRaises(GraphRejected):inspect_cargo_edges(m,bad)
        with self.assertRaises(GraphRejected):inspect_cargo_edges(None,l)

if __name__=='__main__':unittest.main()
