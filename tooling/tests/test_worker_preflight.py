"""Physical target observations never run toolchain shims or install targets."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class WorkerPreflightTests(unittest.TestCase):
    def fixture(self, root):
        binary = root / 'bin'; binary.mkdir()
        for name in ('cargo', 'rustc'):
            (binary / name).write_text('#!/bin/sh\ntouch SHOULD_NOT_EXECUTE\n')
            (binary / name).chmod(0o700)
        libs = root / 'lib/rustlib/wasm32-unknown-unknown/lib'; libs.mkdir(parents=True)
        for name in ('core', 'alloc', 'std', 'compiler_builtins'):
            (libs / ('lib' + name + '-fixture.rlib')).write_bytes(b'synthetic library')
        return binary, libs

    def test_observation_fingerprints_files_without_starting_any_process(self):
        from worker_preflight import inspect_target
        with tempfile.TemporaryDirectory() as temp, patch('subprocess.run') as native:
            binary, _ = self.fixture(Path(temp))
            report = inspect_target(binary)
            self.assertEqual(report['status'], 'target-files-present-not-build-proof')
            self.assertEqual(len(report['target_files']), 4)
            self.assertEqual(set(report['tools']), {'cargo', 'rustc'})
            native.assert_not_called()
            self.assertFalse((Path(temp) / 'SHOULD_NOT_EXECUTE').exists())

    def test_missing_target_library_or_tool_stops_without_installer(self):
        from worker_preflight import inspect_target, PreflightRejected
        for missing in ('rustc', 'core', 'alloc', 'std', 'compiler_builtins'):
            with self.subTest(missing=missing), tempfile.TemporaryDirectory() as temp, patch('subprocess.run') as native:
                binary, libs = self.fixture(Path(temp))
                ((binary / missing) if missing == 'rustc' else (libs / ('lib' + missing + '-fixture.rlib'))).unlink()
                with self.assertRaises(PreflightRejected): inspect_target(binary)
                native.assert_not_called()

    def test_missing_target_directory_has_actionable_fixed_diagnostic(self):
        from worker_preflight import inspect_target, PreflightRejected
        import shutil
        with tempfile.TemporaryDirectory() as temp:
            binary, libs = self.fixture(Path(temp))
            shutil.rmtree(libs)
            with self.assertRaisesRegex(PreflightRejected, 'WASM target directory unavailable'):
                inspect_target(binary)

    def test_links_cannot_substitute_tools_libraries_or_ancestor(self):
        from worker_preflight import inspect_target, PreflightRejected
        for selection in ('tool', 'library', 'directory'):
            with self.subTest(selection=selection), tempfile.TemporaryDirectory() as temp:
                root = Path(temp); binary, libs = self.fixture(root)
                if selection == 'directory':
                    linked = root / 'linked'; linked.symlink_to(binary, target_is_directory=True)
                    with self.assertRaises(PreflightRejected): inspect_target(linked)
                else:
                    item = binary / 'rustc' if selection == 'tool' else libs / 'libstd-fixture.rlib'
                    saved = root / 'rustup'; item.rename(saved); item.symlink_to(saved)
                    with self.assertRaises(PreflightRejected): inspect_target(binary)


if __name__ == '__main__': unittest.main()
