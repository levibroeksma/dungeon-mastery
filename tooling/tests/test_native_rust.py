"""Quality-command boundary tests; Rust fixtures never enter the project tree."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from native_rust import CheckRejected, check_rust

MANIFEST = b'[package]\nname="quality-fixture"\nversion="0.0.0"\nedition="2021"\n'
LOCK = b'version=3\n[[package]]\nname="quality-fixture"\nversion="0.0.0"\n'
GOOD = b'#[test]\nfn fixture() {\n    let observed = std::hint::black_box(7);\n    assert_eq!(observed, 7);\n}\n'


def project(base, source=GOOD):
    root = base / 'project'; root.mkdir(); (root / 'src').mkdir()
    (root / 'Cargo.toml').write_bytes(MANIFEST); (root / 'Cargo.lock').write_bytes(LOCK)
    (root / 'src/lib.rs').write_bytes(source)
    return root


class BoundaryTests(unittest.TestCase):
    def test_bad_inputs_or_missing_tools_start_no_native_process(self):
        for mutation in ('missing-lock', 'dependency', 'config', 'shim-config', 'link', 'missing-tool'):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as temp:
                root = project(Path(temp))
                if mutation == 'missing-lock': (root / 'Cargo.lock').unlink()
                if mutation == 'dependency':
                    (root / 'Cargo.toml').write_bytes(MANIFEST + b'[dependencies]\nunchecked="=1.0.0"\n')
                    (root / 'Cargo.lock').write_bytes(LOCK + b'dependencies=["unchecked"]\n[[package]]\nname="unchecked"\nversion="1.0.0"\nsource="registry+https://github.com/rust-lang/crates.io-index"\nchecksum="' + b'a'*64 + b'"\n')
                if mutation == 'config': (root / '.cargo').mkdir()
                if mutation == 'shim-config': (root / 'rust-toolchain.toml').write_text('[toolchain]\nchannel="stable"\n')
                if mutation == 'link':
                    (root / 'src/lib.rs').unlink(); (root / 'src/lib.rs').symlink_to(root / 'Cargo.toml')
                with patch('native_rust.shutil.which', return_value=None) as discovery, patch('native_rust.subprocess.run') as process:
                    with self.assertRaises(CheckRejected): check_rust(root)
                    process.assert_not_called()
                    if mutation != 'missing-tool': discovery.assert_not_called()

    def test_dependency_rejection_happens_before_tool_discovery(self):
        with tempfile.TemporaryDirectory() as temp:
            root = project(Path(temp))
            (root / 'Cargo.toml').write_bytes(MANIFEST + b'[dependencies]\nunchecked="=1.0.0"\n')
            with patch('native_rust.shutil.which') as tool, self.assertRaises(CheckRejected): check_rust(root)
            tool.assert_not_called()

    def test_rustup_shim_is_not_executed(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp); root = project(base)
            shim = base / 'rustup'; shim.touch(); shim.chmod(0o700)
            with patch('native_rust.shutil.which', return_value=str(shim)), patch('native_rust.subprocess.run') as process:
                with self.assertRaises(CheckRejected): check_rust(root)
                process.assert_not_called()


    def test_mixed_tool_directories_stop_before_process(self):
        from native_rust import TOOLS
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp); root = project(base); tools = {}
            for name in TOOLS:
                folder = base / ('other' if name == 'rustc' else 'bin')
                folder.mkdir(exist_ok=True); path = folder / name; path.touch(); path.chmod(0o700)
                tools[name] = str(path)
            with patch('native_rust.shutil.which', side_effect=tools.get), patch('native_rust.subprocess.run') as process:
                with self.assertRaises(CheckRejected) as rejected: check_rust(root)
                self.assertIn('Mixed', str(rejected.exception)); process.assert_not_called()


class NativeTests(unittest.TestCase):
    def test_real_native_positive_and_negative_fixtures(self):
        self.assertIsNotNone(shutil.which('cargo'), 'Preinstalled physical Rust toolchain required')
        cases = {'pass': GOOD, 'test': GOOD.replace(b'observed, 7', b'observed, 8'),
                 'compile': b'pub fn broken() -> u32 {\n    "not a number"\n}\n',
                 'format': b'pub fn compact()->u32{7}\n',
                 'lint': b'pub fn warning() {\n    let unused = 7;\n}\n',
                 'example': GOOD, 'bench': GOOD,
                 'doctest': b'/// ```\n/// let value: u32 = "wrong";\n/// ```\npub fn documented() {}\n'}
        for name, source in cases.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as temp:
                root = project(Path(temp), source)
                if name in ('example', 'bench'):
                    folder = root / ('examples' if name == 'example' else 'benches'); folder.mkdir()
                    (folder / 'bad.rs').write_text('fn main() {\n    let value: u32 = "wrong";\n}\n')
                poison = {'RUSTC_WRAPPER': '/invalid-wrapper', 'RUSTUP_TOOLCHAIN': 'do-not-download',
                          'CARGO_TARGET_DIR': '/invalid-target', 'RUSTFLAGS': '--invalid-flag',
                          'GH_TOKEN': 'synthetic-not-a-credential'}
                if name == 'pass':
                    with patch.dict(os.environ, poison): report = check_rust(root)
                    self.assertEqual(report['files']['src/lib.rs'], hashlib.sha256(GOOD).hexdigest())
                    self.assertEqual(report['stages'], ['format', 'clippy', 'test', 'doctest'])
                    print('RUST NATIVE PASS:', json.dumps(report, sort_keys=True))
                else:
                    with patch.dict(os.environ, poison), self.assertRaises(CheckRejected) as rejected: check_rust(root)
                    expected = name if name in ('test', 'doctest') else ('format' if name == 'format' else 'clippy')
                    self.assertIn(expected, str(rejected.exception))
                    print('RUST NEGATIVE PASS:', name, str(rejected.exception))
                self.assertFalse((root / 'target').exists())
                self.assertEqual((root / 'Cargo.lock').read_bytes(), LOCK)
                self.assertEqual((root / 'src/lib.rs').read_bytes(), source)


def load_tests(loader, tests, pattern):
    return loader.loadTestsFromTestCase(BoundaryTests)


if __name__ == '__main__':
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(NativeTests)).wasSuccessful())
