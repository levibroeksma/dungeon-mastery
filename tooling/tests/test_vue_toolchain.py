"""Binding/preflight boundaries and explicit real materialization proof."""
import hashlib
import io
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import vue_toolchain
from dependency_install import InstallRejected
from security_review import ReviewRejected


class BoundaryTests(unittest.TestCase):
    def test_structural_cli_never_contacts_sources_or_installs(self):
        with patch.object(sys, 'argv', ['vue_toolchain.py', '--verify-toolchain']), \
             patch.object(vue_toolchain, 'require_clean_review') as review, \
             patch.object(vue_toolchain, 'install_locked') as install:
            self.assertEqual(vue_toolchain.main(), 0)
            review.assert_not_called(); install.assert_not_called()

    def test_changed_bindings_stop_before_security_or_install(self):
        for binding in ('MANIFEST_SHA256', 'LOCK_SHA256'):
            with self.subTest(binding=binding), patch.object(vue_toolchain, binding, '0' * 64), \
                 patch.object(vue_toolchain, 'require_clean_review') as review, \
                 patch.object(vue_toolchain, 'install_locked') as install:
                with self.assertRaises(vue_toolchain.ToolchainRejected):
                    vue_toolchain.materialize(Path('/unused-synthetic-output'))
                review.assert_not_called(); install.assert_not_called()

    def test_missing_and_linked_inputs_stop_before_review(self):
        for mode in ('missing', 'file-link', 'directory-link'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as temp:
                base = Path(temp); root = base / 'vue'; root.mkdir()
                outside = base / 'outside'; outside.mkdir()
                for name in ('package.json', 'package-lock.json'):
                    (outside / name).write_bytes((vue_toolchain.ROOT / name).read_bytes())
                if mode == 'file-link':
                    (root / 'package.json').symlink_to(outside / 'package.json')
                    (root / 'package-lock.json').write_bytes((outside / 'package-lock.json').read_bytes())
                if mode == 'directory-link':
                    root.rmdir(); root.symlink_to(outside, target_is_directory=True)
                with patch.object(vue_toolchain, 'ROOT', root), \
                     patch.object(vue_toolchain, 'require_clean_review') as review, \
                     patch.object(vue_toolchain, 'install_locked') as install:
                    with self.assertRaises(vue_toolchain.ToolchainRejected): vue_toolchain.materialize(base / 'output')
                    review.assert_not_called(); install.assert_not_called()

    def test_missing_security_or_install_proof_never_falls_back(self):
        for stage in ('review', 'install'):
            with self.subTest(stage=stage), \
                 patch.object(vue_toolchain, 'require_clean_review', return_value={'findings': []}) as review, \
                 patch.object(vue_toolchain, 'install_locked') as install:
                if stage == 'review': review.side_effect = ReviewRejected('synthetic')
                else: install.side_effect = InstallRejected('synthetic')
                with self.assertRaises(vue_toolchain.ToolchainRejected):
                    vue_toolchain.materialize(Path('/unused-synthetic-output'))
                if stage == 'review': install.assert_not_called()
                else: install.assert_called_once()

    def test_every_call_repeats_whole_repository_review_and_full_gate(self):
        with patch.object(vue_toolchain, 'require_clean_review', return_value={'findings': []}) as review, \
             patch.object(vue_toolchain, 'install_locked', return_value={'mode': 'offline-no-package-execution'}) as install:
            for name in ('first', 'repeat'):
                output = Path('/synthetic-' + name)
                report = vue_toolchain.materialize(output)
                self.assertEqual(report['installation']['mode'], 'offline-no-package-execution')
                review.assert_called_with(vue_toolchain.ROOT.parent.parent, npm_runtime_caret=True, npm_runtime_peers=True)
                install.assert_called_with('npm', vue_toolchain.ROOT, output,
                    manifest_sha256=vue_toolchain.MANIFEST_SHA256,
                    lock_sha256=vue_toolchain.LOCK_SHA256, npm_runtime_caret=True)
            self.assertEqual(review.call_count, 2); self.assertEqual(install.call_count, 2)


def payload(root):
    result = {}
    for path in root.rglob('*'):
        if path.is_symlink(): raise AssertionError('Linked result')
        if path.is_file() and path.relative_to(root).as_posix() != 'dependency-evidence.json':
            result[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def prove_materialization():
    """Explicit only: real public artifacts; no compiler loading/execution."""
    with tempfile.TemporaryDirectory(prefix='dm-vue-proof-') as temp:
        base = Path(temp); before = payload(vue_toolchain.ROOT)
        reports = []
        for name in ('first', 'repeat'):
            captured = io.StringIO()
            with patch.object(sys, 'argv', ['vue_toolchain.py', '--output', str(base / name)]), redirect_stdout(captured):
                status = vue_toolchain.main()
            if status != 0: raise AssertionError('Fresh Vue materialization CLI rejected')
            reports.append(json.loads(captured.getvalue()))
        expected = {entry['name'] if 'name' in entry else location.removeprefix('node_modules/'): entry['version']
                    for location, entry in json.loads((vue_toolchain.ROOT / 'package-lock.json').read_bytes())['packages'].items()
                    if location}
        if before != payload(vue_toolchain.ROOT): raise AssertionError('Toolchain inputs changed')
        first = payload(base / 'first'); second = payload(base / 'repeat')
        if first != second: raise AssertionError('Materialized bytes differ')
        for report in reports:
            install = report['installation']
            actual = {entry['package']: entry['version'] for entry in install['artifacts']}
            if actual != expected or len(install['artifacts']) != 18: raise AssertionError('Incomplete selected closure')
            if install['npm_requirement_profile'] != 'stable-runtime-caret-v1': raise AssertionError('Wrong profile')
            if install['mode'] != 'offline-no-package-execution': raise AssertionError('Wrong mode')
        print(json.dumps({'reports': reports, 'identical_files': len(first),
              'payload_sha256': hashlib.sha256(json.dumps(first, sort_keys=True).encode()).hexdigest()}, sort_keys=True))


if __name__ == '__main__':
    prove_materialization()
