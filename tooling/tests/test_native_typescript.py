"""Boundary and actual compiler fixtures for the standalone TypeScript profile."""
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import ExitStack
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from native_typescript import CheckRejected, check_typescript

VALUE = b'export const observed: number = 7;\n'
TEST = b'import { observed } from "./value.js";\n\nif (observed !== 7) {\n  throw new Error("Synthetic assertion failed");\n}\n'


def project(base):
    root = base / 'source'; root.mkdir()
    (root / 'value.ts').write_bytes(VALUE)
    (root / 'value.test.ts').write_bytes(TEST)
    return root


class BoundaryTests(unittest.TestCase):
    def run_bounded(self, *, expire_after=None, fail_stage=None, mutate=None):
        from native_typescript import InvocationRejected
        from native_process import NativeProcessRejected
        with tempfile.TemporaryDirectory() as temp, ExitStack() as stack:
            base = Path(temp); root = project(base)
            node = base / 'node'; node.write_bytes(b'synthetic physical node')
            events = []; commands = []; captured = {}
            rejected = InvocationRejected('Synthetic expired approval')

            def boundary():
                previous = next((event for event in reversed(events) if event != 'boundary'), 'start')
                events.append('boundary')
                if previous == expire_after:
                    raise rejected

            def install(_manager, _toolchain, destination, **_kwargs):
                events.append('install')
                compiler = destination / 'node_modules/typescript/lib'
                compiler.mkdir(parents=True)
                (compiler / 'typescript.js').write_bytes(b'synthetic compiler')
                return {}

            def process(command, **kwargs):
                stage = ('node' if command[-1] == '--version' else
                         'test' if '--test' in command else command[-2])
                commands.append(stage); events.append(stage)
                if stage != 'node':
                    captured.update(driver=Path(command[2]) if stage != 'test' else captured['driver'])
                if mutate:
                    mutate(stage, command, root, node, captured)
                if stage == fail_stage:
                    raise NativeProcessRejected('exit')
                return 'v24.22.3' if stage == 'node' else ''

            stack.enter_context(patch('native_typescript._node', return_value=node))
            stack.enter_context(patch('native_typescript.verify_toolchain', return_value=base))
            stack.enter_context(patch('native_typescript.install_locked', side_effect=install))
            stack.enter_context(patch('native_typescript.run_captured', side_effect=process))
            try:
                result = check_typescript(root, _boundary=boundary)
            except CheckRejected as error:
                result = error
            return result, rejected, commands, events

    def test_approval_expiry_stops_each_delegated_stage_including_failure(self):
        for stage, failed in (('start', None), ('node', None), ('install', None),
                              ('format', None), ('emit', None),
                              ('format', 'format'), ('test', 'test')):
            with self.subTest(stage=stage, failed=failed):
                result, rejected, commands, events = self.run_bounded(
                    expire_after=stage, fail_stage=failed)
                self.assertIs(result, rejected)
                if stage == 'start': self.assertEqual(commands, [])
                elif stage == 'install': self.assertEqual(commands, ['node'])
                else: self.assertEqual(commands[-1], stage)
                self.assertEqual(events[-1], 'boundary')
                if stage == 'format': self.assertNotIn('typecheck', commands)
                if stage == 'emit': self.assertNotIn('test', commands)
                if stage == 'node': self.assertNotIn('install', events)

    def test_ordinary_native_failure_remains_stage_specific_after_boundary_check(self):
        from native_typescript import InvocationRejected
        result, _, commands, events = self.run_bounded(fail_stage='format')
        self.assertIsInstance(result, CheckRejected)
        self.assertNotIsInstance(result, InvocationRejected)
        self.assertEqual(str(result), 'TypeScript check failed: format')
        self.assertEqual(commands, ['node', 'format'])
        self.assertEqual(events[-1], 'boundary')

    def test_boundaries_surround_install_and_every_native_command(self):
        result, _, commands, events = self.run_bounded()
        self.assertIsInstance(result, dict)
        self.assertEqual(commands, ['node', 'format', 'typecheck', 'lint', 'emit', 'test'])
        for index, event in enumerate(events):
            if event != 'boundary':
                self.assertEqual(events[index - 1], 'boundary')
                self.assertEqual(events[index + 1], 'boundary')

    def test_integrity_drift_on_failed_stage_is_fatal_and_withholds_native_failure(self):
        from native_typescript import InvocationRejected
        for target in ('source', 'compiler', 'driver', 'node'):
            def mutate(stage, command, root, node, captured):
                if stage != 'format': return
                path = {'source': root / 'value.ts', 'compiler': Path(command[3]),
                        'driver': captured['driver'], 'node': node}[target]
                path.write_bytes(b'synthetic drift')
            with self.subTest(target=target):
                result, _, commands, _ = self.run_bounded(fail_stage='format', mutate=mutate)
                self.assertIsInstance(result, InvocationRejected)
                self.assertEqual(commands, ['node', 'format'])
                self.assertNotIn('sensitive', str(result))

    def test_cli_reviews_all_toolchains_without_changing_ts_install_profile(self):
        import native_typescript
        with patch.object(sys, 'argv', ['native_typescript.py', '--project', '/synthetic-source']), \
             patch('native_typescript.require_clean_review') as review, \
             patch('native_typescript.check_typescript', return_value={}) as check:
            self.assertEqual(native_typescript.main(), 0)
            review.assert_called_once_with(native_typescript.TOOLING.parent, npm_runtime_caret=True, npm_runtime_peers=True)
            check.assert_called_once_with(Path('/synthetic-source'))

    def test_bad_sources_stop_before_gate_or_native_execution(self):
        for case in ('no-test', 'config', 'package', 'link', 'non-ts', 'invalid-utf8', 'missing-node'):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                root = project(Path(temp))
                if case == 'no-test': (root / 'value.test.ts').unlink()
                if case == 'config': (root / 'tsconfig.json').write_text('{}')
                if case == 'package': (root / 'package.json').write_text('{}')
                if case == 'link':
                    (root / 'value.ts').unlink(); (root / 'value.ts').symlink_to(root / 'value.test.ts')
                if case == 'non-ts': (root / 'value.js').write_text('throw 0')
                if case == 'invalid-utf8': (root / 'value.ts').write_bytes(b'\xff')
                with patch('native_typescript.shutil.which', return_value=None), \
                     patch('native_typescript.install_locked') as gate, \
                     patch('native_typescript.run_captured') as process:
                    with self.assertRaises(CheckRejected): check_typescript(root)
                    gate.assert_not_called(); process.assert_not_called()

    def test_node_script_shim_stops_before_gate_or_process(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp); root = project(base)
            shim = base / 'node'; shim.write_text('#!/bin/sh\necho do-not-download\n'); shim.chmod(0o700)
            with patch('native_typescript.shutil.which', return_value=str(shim)), \
                 patch('native_typescript.install_locked') as gate, \
                 patch('native_typescript.run_captured') as process:
                with self.assertRaises(CheckRejected): check_typescript(root)
                gate.assert_not_called(); process.assert_not_called()

    def test_changed_toolchain_binding_stops_before_install(self):
        with tempfile.TemporaryDirectory() as temp:
            root = project(Path(temp))
            with patch('native_typescript.MANIFEST_SHA256', '0' * 64), \
                 patch('native_typescript.install_locked') as gate, \
                 patch('native_typescript.run_captured') as process:
                with self.assertRaises(CheckRejected): check_typescript(root)
                gate.assert_not_called(); process.assert_not_called()

    def test_old_node_stops_before_gate(self):
        with tempfile.TemporaryDirectory() as temp:
            root = project(Path(temp))
            with patch('native_typescript.run_captured', return_value='v18.20.8'), \
                 patch('native_typescript.install_locked') as gate:
                with self.assertRaises(CheckRejected): check_typescript(root)
                gate.assert_not_called()

    def test_missing_gate_evidence_stops_before_compiler_execution(self):
        from dependency_install import InstallRejected
        with tempfile.TemporaryDirectory() as temp:
            root = project(Path(temp))
            with patch('native_typescript.install_locked', side_effect=InstallRejected('synthetic')) as gate, \
                 patch('native_typescript.run_captured', return_value='v24.22.3') as process:
                with self.assertRaises(CheckRejected): check_typescript(root)
                gate.assert_called_once(); process.assert_called_once()
                self.assertNotIn('npm_runtime_caret', gate.call_args.kwargs)
                self.assertEqual(process.call_args.args[0][-1], '--version')


class NativeTests(unittest.TestCase):
    def test_real_compiler_positive_and_negative_fixtures(self):
        cases = ('pass', 'repeat', 'format', 'typecheck', 'lint', 'any', 'cast', 'non-null', 'implicit-any', 'suppression', 'library', 'reference', 'outside-import', 'ambient-import', 'test')
        for case in cases:
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                root = project(Path(temp))
                if case == 'format': (root / 'value.ts').write_text('export const observed:number=7;\n')
                if case == 'typecheck': (root / 'value.ts').write_text('export const observed: number = "wrong";\n')
                if case == 'lint': (root / 'value.ts').write_text('const unused = 0;\nexport const observed: number = 7;\n')
                if case == 'any': (root / 'value.ts').write_text('export const observed: any = 7;\n')
                if case == 'cast': (root / 'value.ts').write_text('export const observed = 7 as number;\n')
                if case == 'non-null': (root / 'value.ts').write_text('const nullable: number | undefined = 7;\nexport const observed: number = nullable!;\n')
                if case == 'implicit-any': (root / 'value.ts').write_text('export const observed: number = 7;\nexport function untyped(value) {\n  return value;\n}\n')
                if case == 'suppression': (root / 'value.ts').write_text('// @ts-ignore\nexport const observed: number = 7;\n')
                if case == 'library': (root / 'value.ts').write_bytes(b'/// <reference lib="dom" />\n' + VALUE)
                if case == 'reference': (root / 'value.ts').write_bytes(b'/// <reference path="./value.test.ts" />\n' + VALUE)
                if case == 'outside-import':
                    (root.parent / 'outside.ts').write_bytes(VALUE)
                    (root / 'value.ts').write_text('export { observed } from "../outside.js";\n')
                if case == 'ambient-import':
                    (root / 'ambient.ts').write_text('declare module "node:fs" {\n  export function existsSync(path: string): boolean;\n}\n')
                    (root / 'value.test.ts').write_bytes(b'import { existsSync } from "node:fs";\n' + TEST + b'if (!existsSync(".")) {\n  throw new Error("Synthetic missing cwd");\n}\n')
                if case == 'test': (root / 'value.test.ts').write_bytes(TEST.replace(b'!== 7', b'!== 8'))
                before = {p.name: p.read_bytes() for p in root.iterdir()}
                poison = {'NODE_OPTIONS': '--require=/invalid-preload', 'NODE_PATH': '/invalid-modules',
                          'GH_TOKEN': 'synthetic-not-a-credential', 'NPM_CONFIG_OFFLINE': 'false'}
                with patch.dict(os.environ, poison):
                    if case in ('pass', 'repeat'):
                        report = check_typescript(root)
                        self.assertEqual(report['stages'], ['format', 'typecheck', 'lint', 'test'])
                        self.assertEqual(report['files']['value.ts'], hashlib.sha256(VALUE).hexdigest())
                        self.assertEqual(report['compiler']['version'], '6.0.3')
                        print('TYPESCRIPT NATIVE PASS:', json.dumps(report, sort_keys=True))
                    else:
                        with self.assertRaises(CheckRejected) as rejected: check_typescript(root)
                        expected = ('lint' if case in ('any', 'cast', 'non-null', 'suppression') else
                                    'typecheck' if case in ('library', 'reference', 'outside-import', 'ambient-import', 'implicit-any') else case)
                        self.assertIn(expected, str(rejected.exception))
                        self.assertNotIn('invalid-preload', str(rejected.exception))
                        print('TYPESCRIPT NEGATIVE PASS:', case, str(rejected.exception))
                self.assertEqual({p.name: p.read_bytes() for p in root.iterdir()}, before)


def load_tests(loader, tests, pattern):
    return loader.loadTestsFromTestCase(BoundaryTests)


if __name__ == '__main__':
    from security_review import ReviewRejected, require_clean_review
    try:
        require_clean_review(Path(__file__).resolve().parents[2], npm_runtime_caret=True, npm_runtime_peers=True)
    except ReviewRejected as error:
        print('BLOCKED: ' + str(error)); raise SystemExit(1)
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(NativeTests)).wasSuccessful())
