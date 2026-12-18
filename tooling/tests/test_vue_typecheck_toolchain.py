"""The official Vue checker has one fixed fresh materialization route."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import vue_typecheck_toolchain as toolchain


class ToolchainTests(unittest.TestCase):
    def test_drift_stops_before_metadata_and_install(self):
        with patch.object(toolchain, 'verify_inputs', side_effect=ValueError('changed')), \
             patch.object(toolchain, 'install_locked') as install:
            with self.assertRaises(toolchain.ToolchainRejected):
                toolchain.materialize(Path('/synthetic-output'))
            install.assert_not_called()

    def test_each_call_requires_fresh_review_and_full_peer_materialization(self):
        with patch.object(toolchain, 'verify_inputs', return_value=toolchain.ROOT), \
             patch.object(toolchain, 'install_locked', return_value={'mode': 'offline-no-package-execution', 'security': {'findings': []}}) as install:
            for name in ('first', 'repeat'):
                output = Path('/synthetic-' + name)
                report = toolchain.materialize(output)
                self.assertEqual(report['installation']['mode'], 'offline-no-package-execution')
                self.assertEqual(report['security'], {'findings': []})
                install.assert_called_with('npm', toolchain.ROOT, output,
                    manifest_sha256=toolchain.MANIFEST_SHA256, lock_sha256=toolchain.LOCK_SHA256,
                    npm_runtime_caret=True, npm_runtime_peers=True)
            self.assertEqual(install.call_count, 2)

    def test_missing_security_or_failing_full_gate_cannot_fall_back(self):
        for response in ({'mode': 'offline-no-package-execution'}, ValueError('unavailable')):
            with self.subTest(response=type(response).__name__), \
                 patch.object(toolchain, 'verify_inputs', return_value=toolchain.ROOT), \
                 patch.object(toolchain, 'install_locked') as install:
                if isinstance(response, Exception): install.side_effect = response
                else: install.return_value = response
                with self.assertRaises(toolchain.ToolchainRejected):
                    toolchain.materialize(Path('/synthetic-output'))
