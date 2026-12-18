"""Mocked public boundaries by default; native fixtures require explicit execution."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from native_vue import CheckRejected, check_vue, _qualify_projects
from vue_hook_disposition import APPROVED_AT, EXPIRES_AT

NOW = datetime(2026, 12, 18, tzinfo=timezone.utc)

APP = '<script setup lang="ts">\nconst count: number = 7;\n</script>\n\n<template>\n  <p>Use this as a label; this satisfies a display rule; v-pre is text. {{ count }}</p>\n</template>\n'
VALUE = 'export const observed: number = 7;\n'
TEST = 'import { observed } from "./value.js";\n\nif (observed !== 7) {\n  throw new Error("Synthetic assertion failed");\n}\n'


def project(base):
    root = base / 'source'; root.mkdir()
    (root / 'App.vue').write_text(APP)
    (root / 'logic').mkdir()
    (root / 'logic/value.ts').write_text(VALUE)
    (root / 'logic/value.test.ts').write_text(TEST)
    return root


def fake_materialize(output):
    for name in ('typescript/lib/typescript.js', 'typescript/lib/tsc.js', 'vue-tsc/index.js', '@vue/compiler-sfc/dist/compiler-sfc.cjs.js', '@vue/compiler-dom/dist/compiler-dom.cjs.js'):
        file = output / 'node_modules' / name
        file.parent.mkdir(parents=True, exist_ok=True); file.write_text('synthetic')
    return {'security': {'synthetic': True}, 'installation': {'synthetic': True}}


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        clock = patch('native_vue.datetime')
        self.clock = clock.start(); self.addCleanup(clock.stop)
        self.clock.now.return_value = NOW

    def test_outside_approval_window_stops_before_materialization(self):
        for now in (APPROVED_AT - timedelta(microseconds=1), EXPIRES_AT):
            with self.subTest(now=now), tempfile.TemporaryDirectory() as temp:
                root = project(Path(temp)); self.clock.now.return_value = now
                with patch('native_vue.materialize') as gate, patch('native_vue.run_captured') as run:
                    with self.assertRaisesRegex(CheckRejected, 'approval expired or unavailable'):
                        check_vue(root)
                    gate.assert_not_called(); run.assert_not_called()

    def test_expiry_during_materialization_stops_before_compiler(self):
        with tempfile.TemporaryDirectory() as temp:
            root = project(Path(temp))
            def gate(output):
                result = fake_materialize(output); self.clock.now.return_value = EXPIRES_AT
                return result
            with patch('native_vue.materialize', side_effect=gate), \
                 patch('native_vue.run_captured', return_value='v24.22.3') as run, \
                 patch('native_vue.check_typescript') as logic:
                with self.assertRaisesRegex(CheckRejected, 'approval expired or unavailable'):
                    check_vue(root)
                run.assert_called_once(); logic.assert_not_called()

    def test_expiry_and_rollback_during_stage_cannot_run_next_stage(self):
        from native_process import NativeProcessRejected
        for failure in (False, True):
            for new_time in (EXPIRES_AT, NOW - timedelta(seconds=1)):
                with self.subTest(failure=failure, new_time=new_time), tempfile.TemporaryDirectory() as temp:
                    root = project(Path(temp)); self.clock.now.return_value = NOW
                    stages = []
                    def run(command, **kwargs):
                        if command[-1] == '--version': return 'v24.22.3'
                        stages.append(command[-2]); self.clock.now.return_value = new_time
                        if failure: raise NativeProcessRejected('exit')
                        return ''
                    with patch('native_vue.materialize', side_effect=fake_materialize), \
                         patch('native_vue.run_captured', side_effect=run), \
                         patch('native_vue.check_typescript') as logic:
                        with self.assertRaisesRegex(CheckRejected, 'approval expired or unavailable|clock moved backward'):
                            check_vue(root)
                        self.assertEqual(stages, ['format']); logic.assert_not_called()

    def test_expiry_during_logic_prevents_success(self):
        for failure in (False, True):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as temp:
                root = project(Path(temp)); self.clock.now.return_value = NOW
                def logic(_, **kwargs):
                    from native_typescript import CheckRejected as TypeScriptRejected
                    self.clock.now.return_value = EXPIRES_AT
                    if failure: raise TypeScriptRejected('synthetic failure')
                    return {}
                with patch('native_vue.materialize', side_effect=fake_materialize), \
                     patch('native_vue.run_captured', return_value='v24.22.3'), \
                     patch('native_vue.check_typescript', side_effect=logic):
                    with self.assertRaisesRegex(CheckRejected, 'approval expired or unavailable'):
                        check_vue(root)

    def test_batch_expiry_is_not_a_fixture_rejection_or_saved_permit(self):
        with tempfile.TemporaryDirectory() as temp:
            roots = []
            for name in ('first', 'second'):
                base = Path(temp) / name; base.mkdir(); roots.append(project(base))
            def logic(_, **kwargs):
                self.clock.now.return_value = EXPIRES_AT
                return {}
            with patch('native_vue.materialize', side_effect=fake_materialize), \
                 patch('native_vue.run_captured', return_value='v24.22.3'), \
                 patch('native_vue.check_typescript', side_effect=logic) as run_logic:
                with self.assertRaisesRegex(CheckRejected, 'approval expired or unavailable'):
                    _qualify_projects(roots)
                run_logic.assert_called_once()

    def test_bad_layout_stops_before_gate(self):
        for case in ('no-vue', 'no-logic-test', 'config', 'asset', 'link', 'utf8'):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                root = project(Path(temp))
                if case == 'no-vue': (root / 'App.vue').unlink()
                if case == 'no-logic-test': (root / 'logic/value.test.ts').unlink()
                if case == 'config': (root / 'tsconfig.json').write_text('{}')
                if case == 'asset': (root / 'asset.css').write_text('')
                if case == 'link': (root / 'linked.vue').symlink_to(root / 'App.vue')
                if case == 'utf8': (root / 'App.vue').write_bytes(b'\xff')
                with patch('native_vue.materialize') as gate, patch('native_vue.run_captured') as run:
                    with self.assertRaises(CheckRejected): check_vue(root)
                    gate.assert_not_called(); run.assert_not_called()

    def test_missing_node_and_old_node_stop_before_gate(self):
        with tempfile.TemporaryDirectory() as temp:
            root = project(Path(temp))
            with patch('native_vue._node', side_effect=ValueError('missing')), patch('native_vue.materialize') as gate:
                with self.assertRaises(CheckRejected): check_vue(root)
                gate.assert_not_called()
            with patch('native_vue.run_captured', return_value='v18.0.0'), patch('native_vue.materialize') as gate:
                with self.assertRaises(CheckRejected): check_vue(root)
                gate.assert_not_called()

    def test_missing_fresh_evidence_stops_before_compiler(self):
        with tempfile.TemporaryDirectory() as temp:
            root = project(Path(temp))
            with patch('native_vue.materialize', side_effect=ValueError('denied')) as gate, \
                 patch('native_vue.run_captured', return_value='v24.22.3') as run:
                with self.assertRaises(CheckRejected): check_vue(root)
                gate.assert_called_once(); run.assert_called_once()
                self.assertEqual(run.call_args.args[0][-1], '--version')

    def test_repeated_checks_materialize_fresh_and_keep_clean_environment(self):
        with tempfile.TemporaryDirectory() as temp:
            root = project(Path(temp))
            with patch('native_vue.materialize', side_effect=fake_materialize) as materializer, \
                 patch('native_vue.run_captured', return_value='v24.22.3') as run, \
                 patch('native_vue.check_typescript', return_value={'stages': ['test']}) as logic:
                first = check_vue(root); second = check_vue(root)
                self.assertEqual(materializer.call_count, 2); self.assertEqual(logic.call_count, 2)
                self.assertNotEqual(materializer.call_args_list[0].args[0], materializer.call_args_list[1].args[0])
                self.assertEqual(first['files'], second['files'])
                for call in run.call_args_list:
                    self.assertNotIn('NODE_OPTIONS', call.kwargs['env'])
                    self.assertNotIn('NODE_PATH', call.kwargs['env'])
                    self.assertEqual(call.args[0][0], str(Path(call.args[0][0]).resolve()))

    def test_native_failures_withhold_output_and_do_not_run_logic(self):
        from native_process import NativeProcessRejected
        for stage in ('format', 'lint', 'typecheck'):
            with self.subTest(stage=stage), tempfile.TemporaryDirectory() as temp:
                root = project(Path(temp))
                def run(command, **kwargs):
                    if command[-1] == '--version': return 'v24.22.3'
                    if command[-2] == stage: raise NativeProcessRejected('exit')
                    return ''
                with patch('native_vue.materialize', side_effect=fake_materialize), \
                     patch('native_vue.run_captured', side_effect=run), \
                     patch('native_vue.check_typescript') as logic:
                    with self.assertRaisesRegex(CheckRejected, 'Vue check failed: ' + stage): check_vue(root)
                    logic.assert_not_called()

    def test_changed_sources_payload_driver_and_config_are_rejected(self):
        for target in ('source', 'payload', 'driver', 'config'):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as temp:
                root = project(Path(temp))
                def run(command, **kwargs):
                    if command[-1] == '--version': return 'v24.22.3'
                    selected = {'source': Path(command[4]) / 'App.vue',
                                'payload': Path(command[3]) / 'vue-tsc/index.js',
                                'driver': Path(command[2]), 'config': Path(command[5])}[target]
                    selected.write_text('changed')
                    return ''
                with patch('native_vue.materialize', side_effect=fake_materialize), \
                     patch('native_vue.run_captured', side_effect=run), \
                     patch('native_vue.check_typescript') as logic:
                    with self.assertRaises(CheckRejected): check_vue(root)
                    logic.assert_not_called()

    def test_physical_node_identity_drift_stops_before_compiler(self):
        with tempfile.TemporaryDirectory() as temp:
            root = project(Path(temp))
            with patch('native_vue.materialize', side_effect=fake_materialize), \
                 patch('native_vue.run_captured', return_value='v24.22.3') as run, \
                 patch('native_vue._hash', side_effect=['a' * 64, 'b' * 64]), \
                 patch('native_vue.check_typescript') as logic:
                with self.assertRaisesRegex(CheckRejected, 'Physical Node changed'):
                    check_vue(root)
                run.assert_called_once()
                logic.assert_not_called()

    def test_failed_stage_still_checks_immutable_payload(self):
        from native_process import NativeProcessRejected
        with tempfile.TemporaryDirectory() as temp:
            root = project(Path(temp))
            def run(command, **kwargs):
                if command[-1] == '--version': return 'v24.22.3'
                (Path(command[3]) / 'vue-tsc/index.js').write_text('changed')
                raise NativeProcessRejected('exit')
            with patch('native_vue.materialize', side_effect=fake_materialize), \
                 patch('native_vue.run_captured', side_effect=run), \
                 patch('native_vue.check_typescript') as logic:
                with self.assertRaisesRegex(CheckRejected, 'Verified compiler payload changed'):
                    check_vue(root)
                logic.assert_not_called()

    def test_delegated_logic_fatal_guard_stops_entire_batch(self):
        from native_typescript import InvocationRejected
        with tempfile.TemporaryDirectory() as temp:
            roots = []
            for name in ('first', 'second'):
                base = Path(temp) / name; base.mkdir(); roots.append(project(base))
            def logic(_, *, _boundary):
                _boundary()
                raise InvocationRejected('Synthetic integrity failure')
            with patch('native_vue.materialize', side_effect=fake_materialize), \
                 patch('native_vue.run_captured', return_value='v24.22.3'), \
                 patch('native_vue.check_typescript', side_effect=logic) as delegated:
                with self.assertRaises(InvocationRejected): _qualify_projects(roots)
                delegated.assert_called_once()

    def test_private_integrity_failure_stops_entire_fixture_batch(self):
        for target in ('source', 'config', 'driver'):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as temp:
                roots = []
                for name in ('first', 'second'):
                    base = Path(temp) / name; base.mkdir(); roots.append(project(base))
                stages = []
                def run(command, **kwargs):
                    if command[-1] == '--version': return 'v24.22.3'
                    stages.append(command[-2])
                    if len(stages) == 1:
                        selected = {'source': Path(command[4]) / 'App.vue',
                                    'config': Path(command[5]), 'driver': Path(command[2])}[target]
                        selected.write_text('changed')
                    return ''
                with patch('native_vue.materialize', side_effect=fake_materialize), \
                     patch('native_vue.run_captured', side_effect=run), \
                     patch('native_vue.check_typescript') as logic:
                    with self.assertRaises(CheckRejected): _qualify_projects(roots)
                    self.assertEqual(stages, ['format']); logic.assert_not_called()

    def test_fixture_batch_snapshots_all_sources_before_materialization(self):
        with tempfile.TemporaryDirectory() as temp:
            roots = []
            for name in ('first', 'second'):
                base = Path(temp) / name; base.mkdir(); roots.append(project(base))
            def gate(output):
                result = fake_materialize(output)
                (roots[1] / 'App.vue').write_text(APP.replace('= 7', '= 8'))
                return result
            with patch('native_vue.materialize', side_effect=gate) as materializer, \
                 patch('native_vue.run_captured', return_value='v24.22.3'), \
                 patch('native_vue.check_typescript', return_value={}):
                with self.assertRaisesRegex(CheckRejected, 'Fixture batch changed'):
                    _qualify_projects(roots)
                materializer.assert_called_once()

    def test_fixture_batch_has_one_fresh_gate_and_no_saved_evidence_input(self):
        with tempfile.TemporaryDirectory() as temp:
            roots = []
            for name in ('first', 'second'):
                base = Path(temp) / name; base.mkdir(); roots.append(project(base))
            with patch('native_vue.materialize', side_effect=fake_materialize) as gate, \
                 patch('native_vue.run_captured', return_value='v24.22.3'), \
                 patch('native_vue.check_typescript', return_value={}):
                reports = _qualify_projects(roots)
                self.assertEqual(len(reports), 2)
                self.assertTrue(all(isinstance(report, dict) for report in reports))
                gate.assert_called_once()


class NativeTests(unittest.TestCase):
    def test_actual_sfc_and_pure_logic(self):
        cases = ('pass', 'repeat', 'script', 'template', 'prop', 'event', 'lint', 'format', 'logic', 'template-cast', 'template-non-null', 'template-any', 'template-suppression', 'directive', 'pre', 'generic-pass', 'template-generic', 'for-pass', 'for-alias-escape', 'root-comment-pass', 'root-skip', 'root-unknown', 'root-types', 'root-lib', 'quoted-attribute-pass', 'pre-argument', 'pre-modifier')
        with tempfile.TemporaryDirectory() as temp:
            projects = []
            for case in cases:
                base = Path(temp) / case; base.mkdir(); root = project(base)
                projects.append(root)
                if case == 'script': (root / 'App.vue').write_text(APP.replace('= 7', '= "wrong"'))
                if case == 'template': (root / 'App.vue').write_text(APP.replace('{{ count }}', '{{ missingMember }}'))
                if case in ('prop', 'event'):
                    (root / 'Child.vue').write_text('<script setup lang="ts">\ndefineProps<{ amount: number; }>();\nconst emit = defineEmits<{ change: [value: number]; }>();\n</script>\n\n<template>\n  <button @click="emit(\'change\', 1)">{{ amount }}</button>\n</template>\n')
                    text = '<script setup lang="ts">\nimport Child from "./Child.vue";\nfunction changed(value: number): void {\n  console.log(value);\n}\n</script>\n\n<template>\n  <Child :amount="1" @change="changed" />\n</template>\n'
                    if case == 'prop': text = text.replace(':amount="1"', 'amount="wrong"')
                    else: text = text.replace('value: number', 'value: string')
                    (root / 'App.vue').write_text(text)
                if case in ('generic-pass', 'template-generic'):
                    text = '<script setup lang="ts">\nimport { h } from "vue";\nfunction Generic<T extends number>(props: { value: T; }) {\n  return h("div", String(props.value));\n}\n</script>\n\n<template>\n  <Generic :value="7" />\n</template>\n'
                    if case == 'template-generic': text = text.replace('  <Generic', '  <!-- @vue-generic {any} -->\n  <Generic').replace(':value="7"', 'value="wrong"')
                    (root / 'App.vue').write_text(text)
                if case in ('for-pass', 'for-alias-escape'):
                    text = APP.replace('const count: number = 7;', 'const count: number = 7;\nconst values = [7];').replace('<p>', '<p v-for="value in values" :key="value">').replace('{{ count }}', '{{ count }} {{ value }}')
                    if case == 'for-alias-escape': text = text.replace('const values = [7];', 'const values = [[7]];').replace('value in values', '[value = count as any] in values')
                    (root / 'App.vue').write_text(text)
                if case == 'quoted-attribute-pass':
                    (root / 'App.vue').write_text(APP.replace('<p>', '<p title="foo > v-pre">'))
                if case in ('pre-argument', 'pre-modifier'):
                    marker = 'v-pre:any' if case == 'pre-argument' else 'v-pre.foo'
                    (root / 'App.vue').write_text(APP.replace('<p>', '<p ' + marker + '>'))
                if case == 'root-comment-pass':
                    (root / 'App.vue').write_text('<!-- Documentation mentioning @skipTemplateCodegen true in prose. -->\n' + APP)
                if case.startswith('root-') and case != 'root-comment-pass':
                    option = {'root-skip': '@skipTemplateCodegen true', 'root-unknown': '@checkUnknownProps false',
                              'root-types': '@typesRoot "/unreviewed"', 'root-lib': '@lib "unreviewed"'}[case]
                    (root / 'App.vue').write_text('<!-- ' + option + ' -->\n' + APP)
                if case == 'lint': (root / 'App.vue').write_text(APP.replace(': number', ': any'))
                if case == 'format': (root / 'App.vue').write_text(APP.replace(': number =', ':number='))
                if case == 'logic': (root / 'logic/value.test.ts').write_text(TEST.replace('!== 7', '!== 8'))
                if case == 'template-cast': (root / 'App.vue').write_text(APP.replace('{{ count }}', '{{ count as number }}'))
                if case == 'template-non-null': (root / 'App.vue').write_text(APP.replace('{{ count }}', '{{ count! }}'))
                if case == 'template-any': (root / 'App.vue').write_text(APP.replace('{{ count }}', '{{ $any(count) }}'))
                if case == 'template-suppression': (root / 'App.vue').write_text(APP.replace('<template>', '<template>\n  <!-- @vue-ignore -->'))
                if case == 'directive': (root / 'App.vue').write_text(APP.replace('<p>', '<p v-unreviewed>'))
                if case == 'pre': (root / 'App.vue').write_text(APP.replace('<p>', '<p v-pre>'))
            results = _qualify_projects(projects)
            for case, report in zip(cases, results):
                with self.subTest(case=case):
                    if case in ('pass', 'repeat', 'generic-pass', 'for-pass', 'root-comment-pass', 'quoted-attribute-pass'):
                        self.assertIsInstance(report, dict)
                        self.assertEqual(report['stages'], ['format', 'lint', 'typecheck', 'logic-test'])
                        print('VUE NATIVE PASS:', json.dumps(report, sort_keys=True))
                    else:
                        self.assertIsInstance(report, CheckRejected)
                        expected = ('lint' if case in ('lint', 'template-cast', 'template-non-null', 'template-any') else
                                    'format' if case in ('format', 'template-suppression', 'directive', 'pre', 'template-generic', 'for-alias-escape', 'root-skip', 'root-unknown', 'root-types', 'root-lib', 'pre-argument', 'pre-modifier') else
                                    'logic-test' if case == 'logic' else 'typecheck')
                        self.assertEqual(str(report), 'Vue check failed: ' + expected)
                        print('VUE NEGATIVE PASS:', case, str(report))



def load_tests(loader, tests, pattern):
    return loader.loadTestsFromTestCase(BoundaryTests)


if __name__ == '__main__':
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(NativeTests)).wasSuccessful())
