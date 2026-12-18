"""Missing parser proof and source drift never become an empty green graph."""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import architecture


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        clock=patch.object(architecture,'_approval_clock',return_value=lambda:None)
        clock.start();self.addCleanup(clock.stop)

    def test_absent_application_source_is_explicitly_not_applicable(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(architecture,'REPO',Path(temp)), \
             patch.object(architecture,'_extract_batches') as extract:
            report=architecture.inspect_project(Path(temp))
            self.assertEqual(report['frontend']['status'],'not-applicable')
            self.assertEqual(report['frontend']['analyzed_files'],0)
            self.assertEqual(report['backend']['status'],'not-applicable')
            extract.assert_not_called()

    def test_incomplete_or_wrong_parser_inventory_rejects(self):
        payload={'files':[{'path':'apps/web/src/shared/value.ts','text':'export const value = 1;'}]}
        good={'files':[{'path':payload['files'][0]['path'],'imports':[],
                       'complexity':{'functions':0,'branches':0},'tokens':['export','const']}]}
        self.assertEqual(len(architecture._validate_records(payload,good)),1)
        for case in ('missing','extra','wrong-path','imports','kind','bool-count','tokens'):
            report=deepcopy(good)
            if case=='missing': report['files']=[]
            if case=='extra': report['files']*=2
            if case=='wrong-path': report['files'][0]['path']='outside.ts'
            if case=='imports': del report['files'][0]['imports']
            if case=='kind': report['files'][0]['imports']=[{'specifier':'./x','kind':'unknown'}]
            if case=='bool-count': report['files'][0]['complexity']['functions']=True
            if case=='tokens': report['files'][0]['tokens']=[3]
            with self.subTest(case=case), self.assertRaises(architecture.ArchitectureRejected):
                architecture._validate_records(payload,report)

    def test_unsupported_or_linked_sources_stop_before_extraction(self):
        for mode in ('link','other-extension'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as temp:
                root=Path(temp);src=root/'apps/web/src';src.mkdir(parents=True)
                if mode=='link': (src/'value.ts').symlink_to(root/'missing')
                else: (src/'value.js').write_text('export const value = 1;')
                with patch.object(architecture,'REPO',root),patch.object(architecture,'_extract_batches') as extract:
                    with self.assertRaises(architecture.ArchitectureRejected): architecture.inspect_project(root)
                    extract.assert_not_called()

    def test_dangling_or_ancestor_links_cannot_be_not_applicable(self):
        for name in ('apps/web/src','apps','crates','apps/api','Cargo.toml'):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temp:
                root=Path(temp);link=root/name;link.parent.mkdir(parents=True,exist_ok=True)
                link.symlink_to(root/'missing')
                with patch.object(architecture,'REPO',root):
                    with self.assertRaises(architecture.ArchitectureRejected): architecture.inspect_project(root)

    def test_rust_raw_signals_distinguish_categories_without_metric_gate(self):
        import json
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);crate=root/'crates/core';src=crate/'src';src.mkdir(parents=True)
            (crate/'Cargo.toml').write_text('[package]\nname="core"\nversion="1.0.0"\n')
            (crate/'architecture-role.json').write_text('{"role":"core"}')
            (crate/'source-classification.json').write_text(json.dumps({'generated':{'src/two.rs':'synthetic generator proof'}}))
            body=''.join('pub fn observed_'+str(i)+'() {}\n' for i in range(8))
            (src/'one.rs').write_text(body);(src/'two.rs').write_text(body)
            with patch.object(architecture,'REPO',root): report=architecture.inspect_project(root)
            self.assertFalse(report['findings'])
            self.assertEqual(report['backend']['analyzed_source_files'],2)
            self.assertEqual({r['category'] for r in report['backend']['source_metrics']},{'handwritten','generated'})
            self.assertTrue(report['backend']['duplicates'])
            self.assertEqual(report['backend']['complexity_profile'],'raw-file-size-no-rust-function-or-cyclomatic-claim')

    def test_orphan_rust_source_does_not_produce_empty_green(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);src=root/'crates/orphan/src';src.mkdir(parents=True)
            (src/'lib.rs').write_text('pub fn observed() {}\n')
            with patch.object(architecture,'REPO',root): report=architecture.inspect_project(root)
            self.assertTrue(report['findings'])
            self.assertEqual(report['backend']['analyzed_source_files'],1)

    def test_changed_original_driver_during_gate_stops_before_parser(self):
        import json
        from test_native_vue import fake_materialize
        with tempfile.TemporaryDirectory() as temp:
            tooling=Path(temp);driver=tooling/'architecture-driver.cjs';driver.write_text('reviewed')
            def gate(output):
                evidence=fake_materialize(output);driver.write_text('changed');return evidence
            with patch.object(architecture,'TOOLING',tooling), \
                 patch.object(architecture,'materialize',side_effect=gate), \
                 patch.object(architecture,'run_captured',return_value='v24.22.3') as run:
                with self.assertRaises(architecture.ArchitectureRejected):
                    architecture._extract_batches([{'files':[{'path':'value.ts','text':'export {};'}]}])
                run.assert_called_once()

    def test_integrity_failure_on_native_exit_never_counts_as_negative_fixture(self):
        from native_process import NativeProcessRejected
        from test_native_vue import fake_materialize
        payload={'files':[{'path':'value.ts','text':'export {};'}]}
        for target in ('compiler','private-driver','input'):
            with self.subTest(target=target):
                calls=[]
                def run(command,**kwargs):
                    if command[-1]=='--version': return 'v24.22.3'
                    calls.append(command)
                    changed={'compiler':Path(command[-2])/'vue-tsc/index.js',
                             'private-driver':Path(command[2]),'input':Path(command[-1])}[target]
                    changed.write_text('changed')
                    raise NativeProcessRejected('exit')
                with patch.object(architecture,'materialize',side_effect=fake_materialize), \
                     patch.object(architecture,'run_captured',side_effect=run):
                    with self.assertRaises(architecture.ArchitectureRejected):
                        architecture._extract_batches([payload,payload])
                    self.assertEqual(len(calls),1)

    def test_missing_fresh_materialization_does_not_run_parser(self):
        with patch.object(architecture,'materialize',side_effect=ValueError('unavailable')), \
             patch.object(architecture,'run_captured',return_value='v24.22.3') as run:
            with self.assertRaises(architecture.ArchitectureRejected):
                architecture._extract_batches([{'files':[{'path':'value.ts','text':'export const value = 1;'}]}])
            self.assertEqual(run.call_count,1)
