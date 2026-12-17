"""Synthetic responses prove exact fixed-graph rejection before acquisition."""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import dependency_install as installer
from dependency_registry import fetch_npm_declared_package, RegistryRejected
import vue_hook_disposition as policy

NOW = datetime(2026, 12, 18, tzinfo=timezone.utc)
ROOT = Path(__file__).resolve().parents[2]
REVIEW = ROOT / 'docs/supply-chain/reviews/vue-typecheck'


class AcquisitionReached(Exception):
    pass


class BoundaryTests(unittest.TestCase):
    def fixture(self, base):
        project = base / 'vue-typecheck'; project.mkdir()
        manifest = (REVIEW / 'manifest.json').read_bytes()
        lock = (REVIEW / 'lock.json').read_bytes()
        (project / 'package.json').write_bytes(manifest)
        (project / 'package-lock.json').write_bytes(lock)
        commands = {row['name']: row['command'] for row in json.loads((REVIEW / 'hook-commands.json').read_bytes())['records']}
        documents = {}
        for location, entry in json.loads(lock)['packages'].items():
            if not location: continue
            name = location.removeprefix('node_modules/')
            version = entry['version']
            item = {'name': name, 'version': version,
                    'dist': {'tarball': entry['resolved'], 'integrity': entry['integrity']}}
            for field in ('dependencies', 'peerDependencies', 'peerDependenciesMeta', 'bin'):
                if field in entry: item[field] = deepcopy(entry[field])
            if name in commands: item['scripts'] = {'prepublish': commands[name]}
            documents[name] = {'name': name, 'versions': {version: item}, 'time': {version: '2026-12-01T00:00:00Z'}}
        return project, documents

    def install(self, project, output, **changes):
        arguments = dict(manifest_sha256=policy.MANIFEST_SHA256, lock_sha256=policy.LOCK_SHA256,
                         npm_runtime_caret=True, npm_runtime_peers=True)
        arguments.update(changes)
        return installer.install_locked('npm', project, output, **arguments)

    def seams(self, project, documents):
        qualification = {'npm': {'path': '/physical/npm-cli.js'}, 'node': {'path': '/physical/node'}}
        return (patch('dependency_install.SCOPED_NPM_ROOT', project),
                patch('dependency_registry._read_document', side_effect=lambda url: documents[unquote(url.removeprefix('https://registry.npmjs.org/'))]),
                patch('dependency_registry.datetime') , patch('dependency_install.datetime'),
                patch('npm_qualification.qualify_npm_mode', return_value=qualification),
                patch('npm_qualification.verify_npm_qualification'),
                patch('dependency_install.download_artifact', side_effect=AcquisitionReached),
                patch('security_review.require_clean_review', return_value={'findings': [], 'checked_at': NOW.isoformat()}))

    def run_scenario(self, mutate=None, **changes):
        from contextlib import ExitStack
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary); project, documents = self.fixture(base)
            if mutate: mutate(project, documents)
            with ExitStack() as stack:
                controls = [stack.enter_context(seam) for seam in self.seams(project, documents)]
                controls[2].now.return_value = NOW; controls[3].now.return_value = NOW
                return self.install(project, base / 'result', **changes)

    def test_fresh_metadata_hook_drift_stops_before_acquisition(self):
        cases = ('command', 'missing-hook', 'extra-hook', 'unknown-hook', 'gyp', 'source', 'sri')
        for case in cases:
            with self.subTest(case=case):
                def mutate(project, docs):
                    item = docs['csstype']['versions']['3.2.4']
                    if case == 'command': item['scripts']['prepublish'] += ' '
                    elif case == 'missing-hook': item['scripts'] = {}
                    elif case == 'extra-hook': item['scripts']['install'] = 'no'
                    elif case == 'unknown-hook': docs['vue']['versions']['3.5.47']['scripts'] = {'install': 'no'}
                    elif case == 'gyp': docs['vue']['versions']['3.5.47']['gypfile'] = True
                    elif case == 'source': item['dist']['tarball'] = 'https://registry.npmjs.org/csstype/-/csstype-3.2.3.tgz'
                    elif case == 'sri': item['dist']['integrity'] = 'sha512-' + 'A'*86 + '=='
                with self.assertRaises(installer.InstallRejected): self.run_scenario(mutate)

    def test_fixed_root_rejects_rehashed_graph_or_wrong_profile(self):
        def mutate(project, docs):
            path = project / 'package-lock.json'; path.write_bytes(path.read_bytes() + b'\n')
        with self.assertRaises(installer.InstallRejected): self.run_scenario(mutate)
        with self.assertRaises(installer.InstallRejected): self.run_scenario(npm_runtime_peers=False)
        def rehash(project, docs):
            path = project / 'package-lock.json'; path.write_bytes(path.read_bytes() + b'\n')
        with tempfile.TemporaryDirectory() as temporary:
            project, documents = self.fixture(Path(temporary)); rehash(project, documents)
            with patch('dependency_install.SCOPED_NPM_ROOT', project), patch('dependency_install.download_artifact') as download:
                with self.assertRaises(installer.InstallRejected):
                    self.install(project, Path(temporary) / 'result', lock_sha256=hashlib.sha256((project / 'package-lock.json').read_bytes()).hexdigest())
                download.assert_not_called()

    def test_copied_candidate_at_unapproved_root_cannot_acquire_packages(self):
        from contextlib import ExitStack
        with tempfile.TemporaryDirectory() as temporary:
            project, documents = self.fixture(Path(temporary))
            with ExitStack() as stack:
                controls = [stack.enter_context(seam) for seam in self.seams(project, documents)]
                controls[2].now.return_value = NOW; controls[3].now.return_value = NOW
                with patch('dependency_install.SCOPED_NPM_ROOT', project.parent / 'approved'):
                    with self.assertRaises(installer.InstallRejected): self.install(project, Path(temporary) / 'result')
                controls[6].assert_not_called()

    def test_scoped_installer_requires_fresh_security_review_before_package_metadata(self):
        from contextlib import ExitStack
        for failure in ('advisory', 'missing-proof'):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as temporary:
                project, documents = self.fixture(Path(temporary))
                with ExitStack() as stack:
                    controls = [stack.enter_context(seam) for seam in self.seams(project, documents)]
                    controls[2].now.return_value = NOW; controls[3].now.return_value = NOW
                    controls[7].side_effect = ValueError(failure)
                    with self.assertRaises(installer.InstallRejected): self.install(project, Path(temporary) / 'result')
                    controls[1].assert_not_called(); controls[6].assert_not_called()
                    controls[7].assert_called_once_with(project.parents[1], npm_runtime_caret=True, npm_runtime_peers=True)
        with tempfile.TemporaryDirectory() as temporary:
            project, documents = self.fixture(Path(temporary))
            with ExitStack() as stack:
                controls = [stack.enter_context(seam) for seam in self.seams(project, documents)]
                controls[2].now.return_value = NOW; controls[3].now.return_value = NOW
                for i in range(2):
                    with self.assertRaises(AcquisitionReached): self.install(project, Path(temporary) / f'result-{i}')
                self.assertEqual(controls[7].call_count, 2)

    def test_exact_current_metadata_reaches_acquisition_only_after_qualification(self):
        with self.assertRaises(AcquisitionReached): self.run_scenario()

    def test_qualification_failure_and_expiry_stop_before_acquisition(self):
        from contextlib import ExitStack
        for failure in ('qualification', 'expiry', 'identity'):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as temporary:
                project, docs = self.fixture(Path(temporary))
                with ExitStack() as stack:
                    controls = [stack.enter_context(seam) for seam in self.seams(project, docs)]
                    controls[2].now.return_value = NOW; controls[3].now.return_value = NOW
                    if failure == 'qualification': controls[4].side_effect = ValueError('unavailable')
                    if failure == 'identity': controls[5].side_effect = ValueError('changed')
                    if failure == 'expiry': controls[3].now.return_value = policy.EXPIRES_AT
                    with self.assertRaises(installer.InstallRejected): self.install(project, Path(temporary) / 'result')
                    controls[6].assert_not_called()

    def test_expiry_crossing_during_download_blocks_before_archive_or_native(self):
        from contextlib import ExitStack
        with tempfile.TemporaryDirectory() as temporary:
            project, docs = self.fixture(Path(temporary))
            with ExitStack() as stack:
                controls = [stack.enter_context(seam) for seam in self.seams(project, docs)]
                controls[2].now.return_value = NOW; controls[3].now.return_value = NOW
                def acquire(_url):
                    controls[3].now.return_value = policy.EXPIRES_AT
                    return b'inert synthetic transport response'
                controls[6].side_effect = acquire
                with patch('dependency_install._unpack') as unpack, patch('dependency_install._materialize') as native:
                    with self.assertRaises(installer.InstallRejected): self.install(project, Path(temporary) / 'result')
                    controls[6].assert_called_once(); unpack.assert_not_called(); native.assert_not_called()

    def test_boundary_guard_rechecks_before_each_native_command(self):
        from npm_qualification import _fixture
        manifest, lock, inventory, packages = _fixture()
        calls = []
        def boundary():
            calls.append('guard')
            if len(calls) == 5: raise installer.InstallRejected('Expired before ci')
        with tempfile.TemporaryDirectory() as temporary, patch('dependency_install._run', return_value='synthetic npm') as native:
            with self.assertRaises(installer.InstallRejected):
                installer._materialize('npm', Path(temporary), packages, manifest, lock, boundary=boundary)
            self.assertEqual(native.call_count, 2)
            self.assertEqual(native.call_args_list[0].args[0][1], '--version')
            self.assertEqual(native.call_args_list[1].args[0][1:3], ['cache', 'add'])
            self.assertEqual(len(calls), 5)

    def test_archive_hook_and_native_declarations_must_match_fresh_response(self):
        from dependency_locks import read_npm_lock, DeclaredArtifact
        from dependency_registry import npm_execution_bindings
        manifest = (REVIEW / 'manifest.json').read_bytes(); lock = (REVIEW / 'lock.json').read_bytes()
        entry = next(row for row in read_npm_lock(manifest, lock).records if row.package == 'csstype')
        artifact = DeclaredArtifact(entry.source, entry.declared_integrity)
        command = next(row['command'] for row in json.loads((REVIEW / 'hook-commands.json').read_bytes())['records'] if row['name'] == 'csstype')
        package = {'name': 'csstype', 'version': '3.2.4', 'scripts': {'prepublish': command}}
        execution = npm_execution_bindings(package, artifact)
        files = {'package.json': json.dumps(package).encode()}
        installer._archive_manifest('npm', entry, files, set(), npm_runtime_caret=True,
            npm_runtime_peers=True, execution=execution, artifact=artifact)
        for change in ('command', 'missing', 'gypfile', 'implicit-gyp'):
            changed = deepcopy(package); changed_files = dict(files)
            if change == 'command': changed['scripts']['prepublish'] += ' '
            elif change == 'missing': changed['scripts'] = {}
            elif change == 'gypfile': changed['gypfile'] = True
            else: changed_files['binding.gyp'] = b'{}'
            changed_files['package.json'] = json.dumps(changed).encode()
            with self.subTest(change=change), self.assertRaises(installer.InstallRejected):
                installer._archive_manifest('npm', entry, changed_files, set(), npm_runtime_caret=True,
                    npm_runtime_peers=True, execution=execution, artifact=artifact)

    def test_declared_graph_and_execution_bindings_share_one_response(self):
        with tempfile.TemporaryDirectory() as temporary:
            _, documents = self.fixture(Path(temporary))
        document = documents['csstype']
        with patch('dependency_registry._read_document', return_value=document) as transport:
            record = fetch_npm_declared_package('csstype', '3.2.4', clock=lambda: NOW,
                runtime_caret=True, runtime_peers=True, include_execution_bindings=True)
        transport.assert_called_once()
        self.assertEqual(record.execution['hook_sha256'], policy.RULES[('csstype', '3.2.4')]['hook_sha256'])
        self.assertEqual(record.execution['source'], record.declaration.artifact.source)
        with patch('dependency_registry._read_document') as transport:
            for switch in (None, 0, 1, 'true'):
                with self.assertRaises(RegistryRejected):
                    fetch_npm_declared_package('csstype', '3.2.4', include_execution_bindings=switch)
            transport.assert_not_called()
        malformed = deepcopy(document); malformed['versions']['3.2.4']['scripts']['prepublish'] = '\ud800'
        with patch('dependency_registry._read_document', return_value=malformed):
            with self.assertRaises(RegistryRejected):
                fetch_npm_declared_package('csstype', '3.2.4', clock=lambda: NOW,
                    runtime_caret=True, runtime_peers=True, include_execution_bindings=True)


if __name__ == '__main__': unittest.main()
