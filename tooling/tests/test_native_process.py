"""Shared subprocess capture runs only disposable standard-library fixtures."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from native_process import NativeProcessRejected, run_captured


class CaptureTests(unittest.TestCase):
    def run_python(self, source, **options):
        with tempfile.TemporaryDirectory() as temp:
            return run_captured([sys.executable, '-c', source], cwd=temp,
                                env={'PATH': os.defpath, 'CAPTURE_FIXTURE': 'selected'}, **options)

    def test_merged_output_is_decoded_and_stripped(self):
        self.assertEqual(self.run_python('import os; os.write(1,b" first "); os.write(2,b"second\\n")'),
                         'first second')

    def test_raw_output_preserves_git_path_framing(self):
        self.assertEqual(self.run_python('import os; os.write(1,b" leading\\0trailing \\0")',
                                         strip_output=False), ' leading\0trailing \0')

    def test_explicit_cwd_environment_and_closed_stdin(self):
        with tempfile.TemporaryDirectory() as temp:
            source = 'import os,json,sys; print(json.dumps([os.getcwd(), os.getenv("CAPTURE_FIXTURE"), os.getenv("CAPTURE_POISON"), sys.stdin.read()]))'
            with patch.dict(os.environ, {'CAPTURE_POISON': 'must-not-inherit'}):
                result = run_captured([sys.executable, '-c', source], cwd=temp,
                                      env={'PATH': os.defpath, 'CAPTURE_FIXTURE': 'selected'})
            self.assertEqual(json.loads(result), [temp, 'selected', None, ''])

    def test_nonzero_failure_does_not_forward_sensitive_output(self):
        with self.assertRaises(NativeProcessRejected) as rejected:
            self.run_python('import sys; print("synthetic-private-output"); sys.exit(7)')
        self.assertEqual(rejected.exception.reason, 'exit')
        self.assertNotIn('synthetic-private', str(rejected.exception))

    def test_output_limit_is_bytes_and_accepts_exact_boundary(self):
        self.assertEqual(self.run_python('import os; os.write(1,b"abcd")', max_output_bytes=4), 'abcd')
        with self.assertRaises(NativeProcessRejected) as rejected:
            self.run_python('import os; os.write(1,b"abcde")', max_output_bytes=4)
        self.assertEqual(rejected.exception.reason, 'output')
        self.assertNotIn('abcde', str(rejected.exception))
        with self.assertRaises(NativeProcessRejected):
            self.run_python('import os; os.write(1,"é".encode())', max_output_bytes=1)

    def test_nonzero_exit_requires_bounded_decodable_output(self):
        # Failed output must not qualify as an expected negative compile when
        # capture itself violates the command's output contract.
        for output, expected in ((b'abcde', 'output'), (b'\xff', 'unavailable'),
                                 (b'abcd', 'exit')):
            with self.subTest(expected=expected):
                source = f'import os,sys; os.write(1,{output!r}); sys.exit(7)'
                with self.assertRaises(NativeProcessRejected) as rejected:
                    self.run_python(source, max_output_bytes=4)
                self.assertEqual(rejected.exception.reason, expected)
                self.assertNotIn('abcde', str(rejected.exception))
                self.assertNotIn('xff', str(rejected.exception))

    def test_invalid_utf8_is_rejected_without_raw_bytes(self):
        with self.assertRaises(NativeProcessRejected) as rejected:
            self.run_python('import os; os.write(1,b"\\xff")')
        self.assertEqual(rejected.exception.reason, 'unavailable')
        self.assertNotIn('xff', str(rejected.exception))

    def test_timeout_and_os_failures_are_sanitized(self):
        for failure in [subprocess.TimeoutExpired('synthetic-private-command', 0.1,
                                                output=b'private-output'),
                        OSError('synthetic-private-path')]:
            with self.subTest(failure=type(failure).__name__), patch('native_process.subprocess.run', side_effect=failure):
                with self.assertRaises(NativeProcessRejected) as rejected:
                    self.run_python('pass')
                self.assertEqual(rejected.exception.reason, 'unavailable')
                self.assertNotIn('private', str(rejected.exception))
        with self.assertRaises(NativeProcessRejected):
            self.run_python('import time; time.sleep(5)', timeout=0.02)

    def test_default_timeout_and_limit_are_effective(self):
        def execute(command, **kwargs):
            self.assertEqual(kwargs['timeout'], 120)
            self.assertEqual(kwargs['stdin'], subprocess.DEVNULL)
            self.assertIs(kwargs['stdout'], kwargs['stderr'])
            self.assertFalse(kwargs['check'])
            kwargs['stdout'].write(b'x' * (2 * 1024 * 1024 + 1))
            return subprocess.CompletedProcess(command, 0)
        with patch('native_process.subprocess.run', side_effect=execute), self.assertRaises(NativeProcessRejected) as rejected:
            self.run_python('pass')
        self.assertEqual(rejected.exception.reason, 'output')


class EvidenceTests(unittest.TestCase):
    def test_installer_evidence_binds_capture_implementation(self):
        from test_dependency_install import Fixture
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            sources = base / 'gate'; sources.mkdir()
            install_source = sources / 'dependency_install.py'
            install_source.write_bytes(b'unchanged installer')
            capture_source = sources / 'native_process.py'
            capture_source.write_bytes(b'capture implementation before')
            fixture = Fixture(base, 'npm')

            def materialize(ecosystem, stage, packages, manifest, lock):
                work = stage / 'workspace'; work.mkdir()
                (work / 'package.json').write_bytes(manifest)
                (work / 'package-lock.json').write_bytes(lock)
                return work, 'synthetic native tool'

            metadata, artifacts = fixture.seams()
            with metadata, artifacts, patch('dependency_install.__file__', str(install_source)), \
                    patch('dependency_install._materialize', side_effect=materialize), \
                    patch('dependency_install._verify_native_result'), \
                    patch('dependency_install.platform.platform', return_value='synthetic-fixture'), \
                    patch('dependency_install.subprocess.run') as process:
                before = fixture.install(base / 'result-before')['gate_sha256']
                capture_source.write_bytes(b'capture implementation after')
                after = fixture.install(base / 'result-after')['gate_sha256']
                process.assert_not_called()
            self.assertNotEqual(before, after)


if __name__ == '__main__':
    unittest.main()
