"""Synthetic data/pure helpers and mocked NEGATIVE executions; no qualification."""
from contextlib import ExitStack, contextmanager
from datetime import datetime, timezone, timedelta
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import private_rust_wasm as probe
import rust_component as component
import rust_std_findings as findings
from native_process import NativeProcessRejected
import test_rust_component as component_fixtures
from test_rust_component import fixture

REAL_METADATA = component.inspect_metadata

NOW = datetime(2026, 12, 21, tzinfo=timezone.utc)


class ProbeTests(unittest.TestCase):
    def test_unknown_or_nonphysical_tools_reject_before_observation_or_provider(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ('cargo', 'rustc'):
                path = root / name
                path.write_bytes(b'\x7fELFsynthetic tool never executed')
                path.chmod(0o700)
            with patch.object(probe.observation, 'observe') as observe, patch.object(findings, 'review') as review, patch.object(component, '_read') as read, patch.object(probe, 'run_captured') as run:
                for cargo, rustc in ((root/'cargo', root/'rustc'), (Path('cargo'), root/'rustc')):
                    with self.assertRaises(probe.ProbeRejected): probe.qualify(cargo, rustc)
                for operation in (observe, review, read, run): operation.assert_not_called()

    @contextmanager
    def admitted_fixture(self):
        """Bypass real trust only to reach failures; no successful qualify fixture."""
        with ExitStack() as stack:
            tools = {'cargo': Path('/synthetic/bin/cargo'), 'rustc': Path('/synthetic/bin/rustc')}
            snapshot = {'tools': dict(probe.TOOL_HASHES), 'sysroot': '/synthetic',
                        'linker': dict(probe.LINKER_RECORD), 'target_directory_present': False}
            observed = {'profile': 'provided-rust-self-report-and-file-observation-not-build-approval',
                        'tools': dict(probe.TOOL_HASHES), 'sysroot': '/synthetic',
                        'linker': dict(probe.LINKER_RECORD), 'target': component.TARGET,
                        'target_directory_present': False, 'private_outputs_absent': True,
                        'checked_at': NOW.isoformat(),
                        'self_reported_versions': {'rustc': {'release': component.VERSION,
                            'commit-hash': component.RUST_COMMIT, 'host': probe.observation.HOST,
                            'LLVM version': '23.1.5'}, 'cargo': {'release': component.VERSION,
                            'commit-hash': probe.CARGO_COMMIT, 'host': probe.observation.HOST}}}
            std = {'profile': 'fixed-std-findings-and-source-readiness-not-install-approval',
                   'version': component.VERSION, 'channel': 'stable', 'target': component.TARGET,
                   'started_at': NOW.isoformat(), 'checked_at': NOW.isoformat(),
                   'findings': findings.classify(component.VERSION, 'stable', component.TARGET),
                   'sources': {'content_tree_sha': findings.CONTENT_SHA, 'std_blob_shas': dict(findings.STD_BLOBS),
                               'rustsec_record_sha': findings.RUSTSEC_SHA, 'tree_entries': 1540},
                   'source_responses': [{'endpoint': url, 'sha256': 'a'*64} for url in (findings.BLOG_URL, findings.RUSTSEC_URL)]}
            libraries = {component.COMPONENT+'/lib/rustlib/'+component.TARGET+'/lib/libfixture-'+str(i)+'.rlib': b'never executed synthetic data' for i in range(54)}
            inventory = {'library_files': {n: hashlib.sha256(b).hexdigest() for n,b in libraries.items()},
                         'inert_overlay': {}, 'expanded_bytes': 10000}
            operations = {}
            patches = [(probe, '_provided', tools), (probe, '_snapshot', snapshot),
                       (probe, '_now', NOW), (probe.observation, 'observe', observed),
                       (findings, 'review', std), (component, '_read', b'fixture'),
                       (component, 'inspect_metadata', NOW-timedelta(days=20)),
                       (component, '_validated_archive', (inventory, libraries))]
            for owner, name, result in patches:
                operations[name] = stack.enter_context(patch.object(owner, name, return_value=result))
            stack.enter_context(patch.object(component, 'ARTIFACT_SHA256', hashlib.sha256(b'fixture').hexdigest()))
            operations['run'] = stack.enter_context(patch.object(probe, 'run_captured', side_effect=NativeProcessRejected('unavailable')))
            yield tools, observed, std, libraries, operations

    def invoke(self, tools):
        return probe.qualify(tools['cargo'], tools['rustc'])

    def test_wrong_observation_or_core_drift_stops_before_sources(self):
        for change in ('llvm', 'commit', 'cargo', 'target', 'linker', 'core'):
            with self.subTest(change=change), self.admitted_fixture() as (tools, observed, std, libraries, operations):
                if change == 'llvm': observed['self_reported_versions']['rustc']['LLVM version'] = 'unknown'
                if change == 'commit': observed['self_reported_versions']['rustc']['commit-hash'] = '0'*40
                if change == 'cargo': observed['self_reported_versions']['cargo']['commit-hash'] = '0'*40
                if change == 'target': observed['target_directory_present'] = True
                if change == 'linker': observed['linker']['sha256'] = '0'*64
                with ExitStack() as stack:
                    if change == 'core': stack.enter_context(patch.object(probe, '_core_inputs', side_effect=ValueError('private input error')))
                    with self.assertRaises(probe.ProbeRejected) as caught: self.invoke(tools)
                    self.assertNotIn('private input', str(caught.exception))
                operations['review'].assert_not_called(); operations['_read'].assert_not_called(); operations['run'].assert_not_called()

    def test_bad_findings_or_source_binding_blocks_before_component(self):
        for change in ('finding', 'missing', 'version', 'channel', 'target', 'source', 'future', 'stale', 'response'):
            with self.subTest(change=change), self.admitted_fixture() as (tools, observed, std, libraries, operations):
                if change == 'finding': std['findings'][0]['status'] = 'blocked-or-unresolved'
                if change == 'missing': std['findings'].pop()
                if change in ('version','channel','target'): std[change] = 'unsupported'
                if change == 'source': std['sources']['content_tree_sha'] = '0'*40
                if change == 'future': std['checked_at'] = (NOW+timedelta(seconds=1)).isoformat()
                if change == 'stale': std['started_at'] = (NOW-timedelta(seconds=1)).isoformat()
                if change == 'response': std['source_responses'][0]['endpoint'] = 'https://untrusted.invalid'
                with self.assertRaises(probe.ProbeRejected): self.invoke(tools)
                operations['_read'].assert_not_called(); operations['run'].assert_not_called()

    def test_fresh_classifier_unresolved_condition_cannot_become_admission(self):
        with self.admitted_fixture() as (tools, observed, std, libraries, operations):
            std['findings'][0]['status'] = 'blocked-or-unresolved'
            with patch.object(findings, 'classify', return_value=std['findings']):
                with self.assertRaises(probe.ProbeRejected): self.invoke(tools)
            operations['_read'].assert_not_called(); operations['run'].assert_not_called()

    def test_age_metadata_checksum_inventory_and_second_source_fail_before_writer(self):
        for change in ('age', 'manifest', 'checksum', 'count', 'recheck'):
            with self.subTest(change=change), self.admitted_fixture() as (tools, observed, std, libraries, operations), patch.object(probe, '_write_libraries') as writer:
                if change in ('age', 'manifest'): operations['inspect_metadata'].side_effect = component.ComponentRejected('synthetic private metadata')
                if change == 'checksum': operations['_read'].side_effect = [b'fixture', b'fixture', b'changed']
                if change == 'count': libraries.pop(next(iter(libraries)))
                if change == 'recheck': operations['review'].side_effect = [std, findings.FindingsRejected('private source failure')]
                with self.assertRaises(probe.ProbeRejected): self.invoke(tools)
                writer.assert_not_called(); operations['run'].assert_not_called()
                if change in ('age','manifest'): self.assertEqual(operations['_read'].call_count, 2)
                if change == 'checksum': operations['_validated_archive'].assert_not_called()

    def test_transport_and_malformed_helper_records_never_expose_raw_errors(self):
        from http.client import HTTPException
        for mode in ('transport', 'source-schema', 'version-schema'):
            with self.subTest(mode=mode), self.admitted_fixture() as (tools, observed, std, libraries, operations), patch.object(probe, '_write_libraries') as writer:
                if mode == 'transport': operations['_read'].side_effect = HTTPException('private transport detail')
                if mode == 'source-schema': std['sources'] = []
                if mode == 'version-schema': observed['self_reported_versions']['rustc'] = 'malformed'
                with self.assertRaises(probe.ProbeRejected) as caught: self.invoke(tools)
                self.assertNotIn('private transport', str(caught.exception))
                writer.assert_not_called(); operations['run'].assert_not_called()
                if mode == 'transport': self.assertIn('component metadata', str(caught.exception))

    def test_actual_metadata_age_boundary_precedes_artifact_and_target_write(self):
        release, manifest, artifact = fixture()
        published = datetime.fromisoformat(component.PUBLISHED.replace('Z', '+00:00'))
        for delta, reads in ((timedelta(hours=47, minutes=59), 2), (timedelta(hours=48), 3)):
            with self.subTest(delta=delta), self.admitted_fixture() as (tools, observed, std, libraries, operations), patch.object(probe, '_write_libraries') as writer:
                now = published+delta
                operations['_now'].return_value = now
                observed['checked_at'] = std['started_at'] = std['checked_at'] = now.isoformat()
                operations['_read'].side_effect = [release, manifest, b'wrong archive stops admitted metadata case']
                operations['inspect_metadata'].side_effect = REAL_METADATA
                with patch.object(component, 'MANIFEST_SHA256', hashlib.sha256(manifest).hexdigest()), patch.object(component, 'ARTIFACT_SHA256', hashlib.sha256(artifact).hexdigest()):
                    with self.assertRaises(probe.ProbeRejected): self.invoke(tools)
                self.assertEqual(operations['_read'].call_count, reads)
                writer.assert_not_called(); operations['run'].assert_not_called()

    def test_negative_must_be_exit_and_all_failure_paths_remove_private_tree(self):
        for mode in ('unexpected-pass', 'unavailable', 'output', 'core-failed', 'export-failed', 'bad-wasm', 'drift'):
            with self.subTest(mode=mode), self.admitted_fixture() as (tools, observed, std, libraries, operations):
                work_roots = []
                def native(command, *, cwd, env, timeout, max_output_bytes, strip_output):
                    work_roots.append(cwd.parent)
                    self.assertTrue(0 < timeout <= 30); self.assertEqual(max_output_bytes, 16384)
                    self.assertFalse(strip_output); self.assertNotIn('GH_TOKEN', env); self.assertNotIn('RUSTFLAGS', env)
                    self.assertNotIn('RUSTC_WRAPPER', env); self.assertEqual(command[0], str(tools['rustc']))
                    self.assertIn('--sysroot', command); self.assertIn('panic=abort', command)
                    self.assertIn('debuginfo=0', command); self.assertIn('linker=/synthetic/'+probe.observation.LINKER.as_posix(), command)
                    self.assertEqual(command[command.index('--target')+1], component.TARGET)
                    self.assertEqual(command[command.index('--edition')+1], '2021')
                    output = Path(command[command.index('-o')+1])
                    self.assertTrue(output.is_relative_to(cwd.parent))
                    if len(work_roots) == 1:
                        if mode == 'unexpected-pass': return ''
                        if mode in ('unavailable', 'output'): raise NativeProcessRejected(mode)
                        raise NativeProcessRejected('exit')
                    if mode == 'core-failed' or mode == 'export-failed' and len(work_roots) == 3:
                        raise NativeProcessRejected('exit')
                    output.write_bytes(b'not wasm' if mode == 'bad-wasm' else b'\0asm\x01\0\0\0fixture')
                    if mode == 'drift' and len(work_roots) == 3: operations['_snapshot'].side_effect = ValueError('private drift')
                    return ''
                operations['run'].side_effect = native
                with self.assertRaises(probe.ProbeRejected) as caught: self.invoke(tools)
                self.assertNotIn('private drift', str(caught.exception))
                self.assertTrue(work_roots); self.assertTrue(all(not root.exists() for root in work_roots))

    def test_changed_core_or_tools_at_prewrite_recheck_withholds_writer(self):
        for change in ('core', 'tools', 'budget'):
            with self.subTest(change=change), self.admitted_fixture() as (tools, observed, std, libraries, operations), patch.object(probe, '_write_libraries') as writer, ExitStack() as stack:
                if change == 'core':
                    real = probe._core_inputs()
                    stack.enter_context(patch.object(probe, '_core_inputs', side_effect=[real, ValueError('changed')]))
                if change == 'tools': operations['_snapshot'].side_effect = [operations['_snapshot'].return_value, ValueError('changed')]
                if change == 'budget': stack.enter_context(patch.object(probe.time, 'monotonic', side_effect=[0, 301]))
                with self.assertRaises(probe.ProbeRejected): self.invoke(tools)
                writer.assert_not_called(); operations['run'].assert_not_called()


class PureHelpers(unittest.TestCase):
    def test_shared_archive_parser_returns_data_only_without_changing_public_inventory(self):
        artifact = fixture()[2]
        with patch('subprocess.run') as run:
            inventory, libraries = component._validated_archive(artifact)
            self.assertEqual(inventory, component.inspect_archive(artifact))
            self.assertEqual({n:hashlib.sha256(b).hexdigest() for n,b in libraries.items()}, inventory['library_files'])
            self.assertEqual(len(libraries), 4); run.assert_not_called()

    def test_invalid_archive_paths_links_and_inventory_yield_no_bytes(self):
        factory = component_fixtures.ArchiveRejectionTests()
        for kind in ('link', 'traversal', 'unknown'):
            import tarfile
            row = tarfile.TarInfo(component.ARCHIVE_ROOT+('/../escaped' if kind=='traversal' else '/unknown'))
            row.size = 1; data = b'x'
            if kind == 'link': row.type = tarfile.SYMTYPE; row.linkname = '/outside'; row.size = 0; data = b''
            with self.subTest(kind=kind), self.assertRaises(component.ComponentRejected): component._validated_archive(factory.archive((row,data)))

    def test_writer_accepts_only_regular_selected_data_under_empty_private_root(self):
        _, libraries = component._validated_archive(fixture()[2])
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); root.chmod(0o700)
            probe._write_libraries(root, libraries)
            for name, data in libraries.items():
                path = root / name.removeprefix(component.COMPONENT+'/')
                self.assertEqual(path.read_bytes(), data); self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            self.assertFalse((root/'install.sh').exists())
        for bad in ('../escape', '/absolute', 'self-contained/../../escape', 'symlink/escape'):
            with self.subTest(bad=bad), tempfile.TemporaryDirectory() as temp:
                root = Path(temp); root.chmod(0o700)
                with self.assertRaises(probe.ProbeRejected): probe._write_libraries(root, {bad:b'data'})
                self.assertEqual(list(root.iterdir()), [])

    def test_existing_root_or_linked_root_rejects_without_writes(self):
        _, libraries = component._validated_archive(fixture()[2])
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); root.chmod(0o700); (root/'foreign').write_bytes(b'preserve')
            with self.assertRaises(probe.ProbeRejected): probe._write_libraries(root, libraries)
            self.assertEqual((root/'foreign').read_bytes(), b'preserve')
            link = root/'linked'; link.symlink_to(root, target_is_directory=True)
            with self.assertRaises(probe.ProbeRejected): probe._write_libraries(link, libraries)


if __name__ == '__main__': unittest.main()
