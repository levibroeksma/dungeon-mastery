"""Synthetic source data and rejected orchestration, never native proof."""
import inspect
from contextlib import ExitStack, redirect_stdout
from datetime import datetime, timedelta, timezone
from email.message import Message
import hashlib
from io import BytesIO, StringIO
import json
from pathlib import Path
import sys
import tarfile
import unittest
from unittest.mock import Mock, patch
from urllib.error import URLError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sdk_source_inventory as subject


NOW = datetime(2026, 12, 21, 12, tzinfo=timezone.utc)
CARGO = Path('/synthetic/cargo')
RUSTC = Path('/synthetic/rustc')


def archive(files, name='worker', version='0.9.0', extra=()):
    out = BytesIO()
    with tarfile.open(fileobj=out, mode='w:gz') as tar:
        for path, body in files.items():
            member = tarfile.TarInfo(name + '-' + version + '/' + path)
            member.size = len(body)
            tar.addfile(member, BytesIO(body))
        for member in extra:
            tar.addfile(member, BytesIO(b'x' * member.size) if member.isfile() else None)
    return out.getvalue()


def source_files(name='worker', version='0.9.0'):
    return {'Cargo.toml': f'[package]\nname="{name}"\nversion="{version}"\n'.encode(),
            'src/lib.rs': b'compile_error!("DATA ONLY: MUST NEVER EXECUTE");\n'}


def declaration(name):
    return {'alias': name, 'package': name, 'requirement': '^1.0', 'kind': 'normal',
            'optional': False, 'default_features': True, 'features': [],
            'target': None, 'alias_api_confirmed': False}


class RejectedObservation:
    """Synthetic 81-tuple data; EVERY orchestration use must assert rejection.

    Literal lock binding alone is adapted to the synthetic data. Neither this
    fixture nor its mocked observation/bindings establishes native qualification.
    """
    def __init__(self):
        identities = [('worker', '0.9.0'), ('worker-macros', '0.9.0')]
        identities += [('sdk-leaf-' + str(n).zfill(3), '1.0.0') for n in range(79)]
        self.artifacts = {(n, v): archive(source_files(n, v), n, v) for n, v in identities}
        lines = ['version = 4', '[[package]]', 'name = "dungeon-mastery-api"', 'version = "0.0.0"',
                 'dependencies = ["dungeon-mastery-domain", "worker", "worker-macros"]',
                 '[[package]]', 'name = "dungeon-mastery-domain"', 'version = "0.0.0"']
        for name, version in identities:
            lines += ['[[package]]', 'name = ' + json.dumps(name), 'version = ' + json.dumps(version),
                      'source = ' + json.dumps(subject.graph.SOURCE),
                      'checksum = ' + json.dumps(subject._hash(self.artifacts[(name, version)]))]
            if name == 'worker':
                lines += ['dependencies = ' + json.dumps([n for n, _ in identities[2:]])]
        lock = ('\n'.join(lines) + '\n').encode()
        self.lock_sha256 = subject._hash(lock)
        self.report = {'profile': subject.GRAPH_PROFILE,
            'candidate_scope': 'private-fixed-workspace-metadata-only',
            'workspace_members': ['apps/api', 'crates/domain'],
            'selection_qualification': 'synthetic-cargo-generate-lockfile-age-filtered-only',
            'tools': dict(subject.graph.TOOL_HASHES), 'build_marker_absent': True,
            'started_at': NOW.isoformat(), 'checked_at': NOW.isoformat(),
            'lockfile': lock.decode(), 'lock_sha256': self.lock_sha256,
            'manifest_hashes': dict(subject.EXPECTED_MANIFESTS),
            'manifest_sha256': subject.EXPECTED_MANIFESTS['Cargo.toml'],
            'graph': subject.graph.parse_lock(lock, workspace=True), 'candidates': [],
            'versions': {'cargo': 'cargo 1.100.1 (3acc79c0c 2026-11-05)',
                         'rustc': 'rustc 1.100.1 (20ddd0171 2026-11-25)'},
            'http': {'artifact_requests': 0, 'requests': 82, 'index_packages': 81,
                     'index_bytes': 100, 'served_bytes': 100, 'pruned_index_versions': []}}
        for name, version in identities:
            endpoint = subject.metadata_endpoint('cargo', name, version)
            candidate = {'profile': 'read-only-cargo-index-api-candidate-not-install-approval',
                'package': name, 'version': version, 'version_id': 1,
                'checksum': subject._hash(self.artifacts[(name, version)]),
                'published_at': (NOW - timedelta(hours=49)).isoformat(), 'checked_at': NOW.isoformat(),
                'index_sha256': 'a' * 64, 'features': {}, 'dependencies': [],
                'links': None, 'rust_version': None,
                'sources': [{'endpoint': url, 'sha256': 'a' * 64} for url in
                            (subject.index_endpoint(name), endpoint, endpoint + '/dependencies')]}
            if name == 'worker':
                candidate['dependencies'] = [declaration(n) for n, _ in identities[2:]]
            self.report['candidates'].append(candidate)

    def advisory(self, ecosystem, name, version):
        from urllib.parse import urlencode
        return {'ecosystem': ecosystem, 'package': name, 'version': version,
            'checked_at': NOW.isoformat(), 'findings': [],
            'endpoints': ['https://api.github.com/advisories?' + urlencode({
                'ecosystem': 'rust', 'affects': name + '@' + version, 'is_withdrawn': 'false',
                'type': kind, 'per_page': '100'}) for kind in subject.KINDS]}

    def rejected(self, *, advisory=None, download=None, bindings=None, patches=()):
        """Return mocks only after the complete public operation has rejected."""
        capture = StringIO()
        def observation(*args, **kwargs):
            print('synthetic progress must be withheld')
            return self.report
        with ExitStack() as stack:
            stack.enter_context(patch.object(subject, '_now', return_value=NOW))
            stack.enter_context(patch.object(subject, 'EXPECTED_LOCK', self.lock_sha256))
            stack.enter_context(patch.object(subject.graph, 'observe', side_effect=observation))
            bm = stack.enter_context(patch.object(subject, '_bindings', side_effect=bindings or
                                                (lambda *args: {'synthetic': 'negative only'})))
            am = stack.enter_context(patch.object(subject, 'fetch_advisories', side_effect=advisory or self.advisory))
            dm = stack.enter_context(patch.object(subject, '_download', side_effect=download or
                (lambda n, v: self.artifacts[(n, v)])))
            for context in patches:
                stack.enter_context(context)
            with redirect_stdout(capture), unittest.TestCase().assertRaises(subject.InventoryRejected) as error:
                subject.observe_sources(CARGO, RUSTC)
        unittest.TestCase().assertEqual(capture.getvalue(), '')
        return am, dm, bm, str(error.exception)


class PublicBoundaryTests(unittest.TestCase):
    def test_only_physical_tool_arguments_and_fresh_workspace_observation(self):
        self.assertEqual(list(inspect.signature(subject.observe_sources).parameters), ['cargo', 'rustc'])
        with patch.object(subject, '_bindings', return_value={'synthetic': 'negative only'}), \
             patch.object(subject.graph, 'observe', side_effect=subject.graph.GraphRejected('synthetic')) as observe, \
             patch.object(subject, '_download') as artifact:
            with self.assertRaises(subject.InventoryRejected):
                subject.observe_sources(Path('/missing/cargo'), Path('/missing/rustc'))
        observe.assert_called_once_with(Path('/missing/cargo'), Path('/missing/rustc'), workspace=True)
        artifact.assert_not_called()

    def test_initial_tool_or_core_drift_stops_before_metadata_observation(self):
        with patch.object(subject, '_bindings', side_effect=ValueError('sensitive drift')) as bindings, \
             patch.object(subject.graph, 'observe') as observe, patch.object(subject, '_download') as artifact:
            with self.assertRaises(subject.InventoryRejected) as error:
                subject.observe_sources(CARGO, RUSTC)
        bindings.assert_called_once_with(CARGO, RUSTC)
        observe.assert_not_called(); artifact.assert_not_called()
        self.assertNotIn('sensitive', str(error.exception))

    def test_cli_has_no_saved_clock_source_or_output_overrides(self):
        for option in ('--now', '--report', '--candidate', '--url', '--output-root', '--keep', '--skip', '--workspace'):
            with self.subTest(option=option), patch.object(sys, 'argv', ['inventory', '--cargo', '/x', '--rustc', '/y', option, 'x']), \
                 patch.object(subject, 'observe_sources') as observe, redirect_stdout(StringIO()), \
                 patch('sys.stderr', new=StringIO()):
                with self.assertRaises(SystemExit): subject.main()
                observe.assert_not_called()

class CompleteGateTests(unittest.TestCase):
    def test_wrong_profile_hash_graph_identity_declaration_and_sources_never_read_artifacts(self):
        for mutation in ('profile', 'scope', 'members', 'qualification', 'tools', 'marker', 'manifest',
                         'lock-hash', 'lock-bytes', 'graph', 'missing-candidate', 'duplicate-candidate',
                         'candidate-checksum', 'candidate-profile', 'undeclared-edge', 'declaration-schema',
                         'source', 'source-hash', 'http-artifact', 'missing-http', 'versions'):
            fixture = RejectedObservation(); report = fixture.report
            candidate = next(c for c in report['candidates'] if c['package'] == 'worker')
            if mutation == 'profile': report['profile'] = 'other'
            if mutation == 'scope': report['candidate_scope'] = 'other'
            if mutation == 'members': report['workspace_members'].pop()
            if mutation == 'qualification': report['selection_qualification'] = 'unqualified'
            if mutation == 'tools': report['tools']['cargo'] = 'f' * 64
            if mutation == 'marker': report['build_marker_absent'] = False
            if mutation == 'manifest': report['manifest_hashes']['apps/api/Cargo.toml'] = 'f' * 64
            if mutation == 'lock-hash': report['lock_sha256'] = 'f' * 64
            if mutation == 'lock-bytes': report['lockfile'] += '\n'
            if mutation == 'graph': report['graph'][0]['dependencies'] = []
            if mutation == 'missing-candidate': report['candidates'].pop()
            if mutation == 'duplicate-candidate': report['candidates'][-1] = report['candidates'][0]
            if mutation == 'candidate-checksum': candidate['checksum'] = 'f' * 64
            if mutation == 'candidate-profile': candidate['profile'] = 'other'
            if mutation == 'undeclared-edge': candidate['dependencies'].pop()
            if mutation == 'declaration-schema': candidate['dependencies'][0]['optional'] = 'unknown'
            if mutation == 'source': candidate['sources'][-1]['endpoint'] = 'https://outside.invalid/'
            if mutation == 'source-hash': candidate['sources'][0]['sha256'] = 'f' * 64
            if mutation == 'http-artifact': report['http']['artifact_requests'] = 1
            if mutation == 'missing-http': report.pop('http')
            if mutation == 'versions': report['versions']['rustc'] = 'unknown'
            with self.subTest(mutation=mutation):
                am, dm, _, _ = fixture.rejected()
                am.assert_not_called(); dm.assert_not_called()

    def test_unknown_young_future_and_stale_metadata_block_before_advisories(self):
        for field, value in (('published_at', None), ('published_at', (NOW - timedelta(hours=47, minutes=59)).isoformat()),
                             ('published_at', (NOW + timedelta(seconds=1)).isoformat()),
                             ('checked_at', (NOW - timedelta(seconds=1)).isoformat())):
            fixture = RejectedObservation(); fixture.report['candidates'][0][field] = value
            with self.subTest(field=field, value=value):
                am, dm, _, _ = fixture.rejected(); am.assert_not_called(); dm.assert_not_called()
        fixture = RejectedObservation(); fixture.report['started_at'] = (NOW - timedelta(seconds=1)).isoformat()
        am, dm, _, _ = fixture.rejected(); am.assert_not_called(); dm.assert_not_called()

    def test_last_advisory_finding_blocks_every_artifact_for_every_severity(self):
        for severity in ('unknown', 'low', 'medium', 'high', 'critical'):
            fixture = RejectedObservation(); calls = []
            def advisory(ecosystem, name, version):
                calls.append((name, version)); row = fixture.advisory(ecosystem, name, version)
                if len(calls) == 81: row['findings'] = [{'id': 'GHSA-aaaa-bbbb-cccc', 'severity': severity}]
                return row
            with self.subTest(severity=severity):
                am, dm, _, _ = fixture.rejected(advisory=advisory)
                self.assertEqual(am.call_count, 81); self.assertEqual(len(set(calls)), 81); dm.assert_not_called()

    def test_unavailable_mismatched_incomplete_and_stale_advisories_block_every_artifact(self):
        for mutation in ('unavailable', 'missing', 'identity', 'ecosystem', 'endpoints', 'timestamp', 'finding-shape'):
            fixture = RejectedObservation()
            def advisory(ecosystem, name, version):
                row = fixture.advisory(ecosystem, name, version)
                if mutation == 'unavailable': raise ValueError('sensitive provider failure')
                if mutation == 'missing': return None
                if mutation == 'identity': row['version'] = '9.9.9'
                if mutation == 'ecosystem': row['ecosystem'] = 'npm'
                if mutation == 'endpoints': row['endpoints'].pop()
                if mutation == 'timestamp': row['checked_at'] = (NOW - timedelta(seconds=1)).isoformat()
                if mutation == 'finding-shape': row['findings'] = None
                return row
            with self.subTest(mutation=mutation):
                am, dm, _, error = fixture.rejected(advisory=advisory)
                self.assertEqual(am.call_count, 1); dm.assert_not_called(); self.assertNotIn('sensitive', error)

    def test_all_81_advisories_and_fresh_binding_checks_precede_checksum_failure(self):
        fixture = RejectedObservation(); parser = Mock()
        am, dm, bm, error = fixture.rejected(download=lambda n, v: b'changed',
                                            patches=[patch.object(subject, '_unpack', parser)])
        self.assertEqual(am.call_count, 81); self.assertEqual(dm.call_count, 1)
        self.assertEqual(bm.call_count, 3); self.assertIn('checksum', error); parser.assert_not_called()

    def test_tool_core_or_implementation_drift_blocks_after_metadata_before_artifacts_and_at_end(self):
        for changed_at in (2, 3, 4):
            fixture = RejectedObservation(); calls = []
            def bindings(*args):
                calls.append(None)
                return {'binding': 'changed' if len(calls) == changed_at else 'original'}
            with self.subTest(changed_at=changed_at):
                am, dm, _, error = fixture.rejected(bindings=bindings)
                self.assertEqual(am.call_count, 0 if changed_at == 2 else 81)
                self.assertEqual(dm.call_count, 81 if changed_at == 4 else 0)
                self.assertIn('bindings', error)

    def test_changed_metadata_during_advisories_and_final_sources_withholds_report(self):
        for at_end in (False, True):
            fixture = RejectedObservation(); calls = []
            def advisory(ecosystem, name, version):
                row = fixture.advisory(ecosystem, name, version)
                if not at_end: fixture.report['graph'][0]['version'] = '9.9.9'
                return row
            def download(name, version):
                calls.append(None)
                if at_end and len(calls) == 81: fixture.report['lock_sha256'] = 'f' * 64
                return fixture.artifacts[(name, version)]
            with self.subTest(at_end=at_end):
                _, dm, _, _ = fixture.rejected(advisory=advisory, download=download)
                self.assertEqual(dm.call_count, 81 if at_end else 0)

    def test_deadline_before_first_artifact_and_after_a_source_never_returns_report(self):
        for late in (False, True):
            fixture = RejectedObservation(); monotonic = [0]
            def advisory(ecosystem, name, version):
                row = fixture.advisory(ecosystem, name, version)
                if not late: monotonic[0] = subject.SECONDS + 1
                return row
            def download(name, version):
                monotonic[0] = subject.SECONDS + 1
                return fixture.artifacts[(name, version)]
            with self.subTest(late=late):
                _, dm, _, error = fixture.rejected(advisory=advisory, download=download,
                    patches=[patch.object(subject.time, 'monotonic', side_effect=lambda: monotonic[0])])
                self.assertEqual(dm.call_count, 1 if late else 0); self.assertIn('clock/deadline', error)

    def test_end_clock_failure_withholds_all_81_data_catalogues(self):
        fixture = RejectedObservation(); calls = []
        def download(name, version):
            calls.append(None)
            return fixture.artifacts[(name, version)]
        def clock():
            return NOW - timedelta(seconds=1) if len(calls) == 81 else NOW
        _, dm, _, error = fixture.rejected(download=download,
            patches=[patch.object(subject, '_now', side_effect=clock)])
        self.assertEqual(dm.call_count, 81); self.assertIn('clock/deadline', error)

    def test_source_data_never_writes_extracts_installs_or_executes(self):
        fixture = RejectedObservation(); checkpoints = []
        def binding(*args):
            checkpoints.append(None)
            return {'binding': 'drift' if len(checkpoints) == 4 else 'original'}
        operations = [patch('pathlib.Path.write_bytes'), patch('pathlib.Path.write_text'),
            patch('pathlib.Path.mkdir'), patch('tarfile.TarFile.extract'),
            patch('tarfile.TarFile.extractall'), patch('subprocess.run'), patch('subprocess.Popen')]
        with ExitStack() as stack:
            forbidden = [stack.enter_context(operation) for operation in operations]
            am, dm, _, _ = fixture.rejected(bindings=binding)
        self.assertEqual(am.call_count, 81); self.assertEqual(dm.call_count, 81)
        for operation in forbidden: operation.assert_not_called()

    def test_unexpected_provided_tools_or_changed_core_block_before_artifacts(self):
        for failure in (OSError('sensitive missing tool'), ValueError('sensitive changed core')):
            fixture = RejectedObservation()
            def bindings(*args): raise failure
            with self.subTest(failure=type(failure).__name__):
                am, dm, _, error = fixture.rejected(bindings=bindings)
                am.assert_not_called(); dm.assert_not_called(); self.assertNotIn('sensitive', error)

    def test_compressed_expanded_count_and_report_budgets_withhold_success(self):
        for limit in ('MAX_COMPRESSED', 'MAX_EXPANDED', 'MAX_FILES', 'MAX_REPORT'):
            fixture = RejectedObservation()
            # Report bound must allow metadata but reject the larger source report.
            bound = len(subject._json(fixture.report)) + 1 if limit == 'MAX_REPORT' else 1
            with self.subTest(limit=limit):
                _, dm, _, _ = fixture.rejected(patches=[patch.object(subject, limit, bound)])
                self.assertGreaterEqual(dm.call_count, 1)

    def test_malformed_compression_and_tar_errors_are_fixed_rejections(self):
        import gzip
        for body in (b'not gzip', b'\x1f\x8b', gzip.compress(b'not tar')):
            fixture = RejectedObservation(); first = next(r for r in fixture.report['graph'] if r['checksum'])
            identity = (first['package'], first['version'])
            fixture.artifacts[identity] = body
            # Rebind synthetic checksum in the synthetic lock/candidate only.
            old = first['checksum']; new = subject._hash(body)
            fixture.report['lockfile'] = fixture.report['lockfile'].replace(old, new)
            fixture.lock_sha256 = subject._hash(fixture.report['lockfile'].encode())
            fixture.report['lock_sha256'] = fixture.lock_sha256
            first['checksum'] = new
            next(c for c in fixture.report['candidates'] if (c['package'], c['version']) == identity)['checksum'] = new
            with self.subTest(body=body[:3]):
                _, dm, _, _ = fixture.rejected(); self.assertEqual(dm.call_count, 1)


class TransportTests(unittest.TestCase):
    def response(self, *, body=b'bytes', headers=(), status=200, endpoint=None):
        response = Mock(); response.__enter__ = Mock(return_value=response); response.__exit__ = Mock(return_value=False)
        response.status = status; response.geturl.return_value = endpoint or subject._endpoint('worker', '0.9.0')
        response.headers = Message()
        for name, value in headers: response.headers[name] = value
        response.read.return_value = body
        return response

    def test_fixed_public_https_no_auth_and_bounded_one_shot(self):
        response = self.response(headers=(('Content-Length', '5'),))
        with patch.object(subject, 'build_opener') as opener:
            opener.return_value.open.return_value = response
            self.assertEqual(subject._download('worker', '0.9.0'), b'bytes')
        self.assertIsInstance(opener.call_args.args[0], subject.RejectRedirect)
        request = opener.return_value.open.call_args.args[0]
        self.assertEqual(request.full_url, 'https://static.crates.io/crates/worker/worker-0.9.0.crate')
        self.assertEqual(request.get_header('Accept-encoding'), 'identity')
        self.assertIsNone(request.get_header('Authorization'))
        self.assertEqual(opener.return_value.open.call_args.kwargs, {'timeout': 15})
        self.assertEqual(opener.return_value.open.call_count, 1)
        response.read.assert_called_once_with(16 * 1024 * 1024 + 1)

    def test_redirect_link_duplicate_encoding_range_and_lengths_reject(self):
        cases = [dict(status=302), dict(endpoint='https://outside.invalid/archive'),
                 dict(headers=(('Link', 'next'),)), dict(headers=(('Transfer-Encoding', 'chunked'),)),
                 dict(headers=(('Content-Encoding', 'gzip'),)), dict(headers=(('Content-Range', 'bytes 0-4/9'),)),
                 dict(headers=(('Content-Length', '5'), ('content-length', '5'))),
                 dict(headers=(('X-Unknown', 'one'), ('x-unknown', 'two'))),
                 dict(headers=(('Content-Length', '-1'),)), dict(headers=(('Content-Length', '6'),)),
                 dict(headers=(('Content-Length', str(subject.MAX_ARTIFACT + 1)),)),
                 dict(body=b''), dict(body=b'x' * (subject.MAX_ARTIFACT + 1))]
        for case in cases:
            with self.subTest(case={k: v if k != 'body' else len(v) for k, v in case.items()}), \
                 patch.object(subject, 'build_opener') as opener:
                opener.return_value.open.return_value = self.response(**case)
                with self.assertRaises(subject.InventoryRejected): subject._download('worker', '0.9.0')
                self.assertEqual(opener.return_value.open.call_count, 1)

    def test_unavailable_transport_does_not_disclose_or_retry(self):
        with patch.object(subject, 'build_opener') as opener:
            opener.return_value.open.side_effect = URLError('sensitive token/header/provider text')
            with self.assertRaises(subject.InventoryRejected) as error: subject._download('worker', '0.9.0')
        self.assertNotIn('sensitive', str(error.exception)); self.assertEqual(opener.return_value.open.call_count, 1)


class CatalogueTests(unittest.TestCase):
    def test_exact_identity_full_file_hashes_and_capabilities_are_data_only(self):
        files = source_files()
        files['Cargo.toml'] += b'''build = "tools/generate.rs"
links = "example-native"
[lib]
proc-macro = true
path = "src/lib.rs"
[[bin]]
name = "generator"
path = "src/tool.rs"
[dependencies]
example = { version = "1", features = ["x"] }
[target.'cfg(windows)'.build-dependencies]
generator = "2"
[features]
default = ["example/x"]
'''
        files.update({'tools/generate.rs': b'NEVER RUN', 'src/tool.rs': b'NEVER RUN',
                      'src/bin/implicit.rs': b'NEVER RUN', 'schema.proto': b'DATA',
                      'Cargo.toml.orig': b'original data', '.cargo_vcs_info.json': b'not executable'})
        with patch('subprocess.run') as process, patch('tarfile.TarFile.extractall') as extract:
            result = subject._catalogue(subject._unpack(archive(files), 'worker-0.9.0'), 'worker', '0.9.0')
        process.assert_not_called(); extract.assert_not_called()
        self.assertEqual(result['file_count'], len(files))
        self.assertEqual(result['file_bytes'], sum(map(len, files.values())))
        self.assertEqual(result['files'], [{'path': p, 'bytes': len(files[p]), 'sha256': hashlib.sha256(files[p]).hexdigest()} for p in sorted(files)])
        self.assertEqual(result['files_sha256'], hashlib.sha256(subject._json(result['files'])).hexdigest())
        self.assertEqual(result['original_manifest_sha256'], hashlib.sha256(files['Cargo.toml.orig']).hexdigest())
        self.assertEqual(result['vcs_info_sha256'], hashlib.sha256(files['.cargo_vcs_info.json']).hexdigest())
        self.assertTrue(result['capabilities']['proc_macro'])
        self.assertEqual(result['capabilities']['build'], {'specified': True, 'enabled': True, 'path': 'tools/generate.rs', 'file_present': True})
        self.assertEqual(result['capabilities']['automatic_bin_files'], ['src/bin/implicit.rs'])
        self.assertEqual(result['capabilities']['explicit_bins'][0]['name'], 'generator')
        self.assertIn('schema.proto', result['capabilities']['filename_hints'])
        self.assertEqual(len(result['declarations']), 2)
        self.assertEqual(result['feature_count'], 1)
        self.assertEqual(result['capabilities']['links_sha256'], hashlib.sha256(b'example-native').hexdigest())
        self.assertNotIn('NEVER RUN', json.dumps(result)); self.assertNotIn('compile_error', json.dumps(result))

    def test_implicit_disabled_and_explicit_build_declarations(self):
        for build, present, enabled in ((b'', False, False), (b'', True, True), (b'build = false\n', True, False),
                                        (b'build = true\n', True, True), (b'build = "build.rs"\n', True, True)):
            files = source_files(); files['Cargo.toml'] += build
            if present: files['build.rs'] = b'NEVER RUN'
            with self.subTest(build=build, present=present):
                result = subject._catalogue(files, 'worker', '0.9.0')
                self.assertEqual(result['capabilities']['build']['enabled'], enabled)
                self.assertEqual(result['capabilities']['build']['specified'], bool(build))

    def test_legacy_proc_macro_spelling_is_catalogued_and_conflicts_reject(self):
        files = source_files(); files['Cargo.toml'] += b'[lib]\nproc_macro = true\n'
        self.assertTrue(subject._catalogue(files, 'worker', '0.9.0')['capabilities']['proc_macro'])
        files['Cargo.toml'] += b'proc-macro = false\n'
        with self.assertRaises(subject.InventoryRejected): subject._catalogue(files, 'worker', '0.9.0')

    def test_wrong_identity_missing_manifest_declaration_and_source_override_reject(self):
        for mutation in ('name', 'version', 'missing', 'build', 'lib', 'proc-macro', 'bin', 'path-dependency', 'workspace'):
            files = source_files()
            if mutation == 'name': files = source_files('other')
            if mutation == 'version': files = source_files(version='9.9.9')
            if mutation == 'missing': files.pop('Cargo.toml')
            if mutation == 'build': files['Cargo.toml'] += b'build = "missing.rs"\n'
            if mutation == 'lib': files['Cargo.toml'] += b'[lib]\npath="missing.rs"\n'
            if mutation == 'proc-macro': files['Cargo.toml'] += b'[lib]\nproc-macro="unknown"\n'
            if mutation == 'bin': files['Cargo.toml'] += b'[[bin]]\nname="tool"\npath="missing.rs"\n'
            if mutation == 'path-dependency': files['Cargo.toml'] += b'[dependencies]\nexample={path="../outside"}\n'
            if mutation == 'workspace': files['Cargo.toml'] += b'[workspace]\n'
            with self.subTest(mutation=mutation), self.assertRaises(subject.InventoryRejected):
                subject._catalogue(files, 'worker', '0.9.0')

    def test_source_paths_and_manifest_and_file_count_bounds(self):
        for path in ('../escape', '/absolute', 'a//b', 'a\\b', 'control\nname', 'x' * 513,
                     'ghp_' + 'a' * 36):
            files = source_files(); files[path] = b'DATA'
            with self.subTest(path=path[:10]), self.assertRaises(subject.InventoryRejected):
                subject._catalogue(files, 'worker', '0.9.0')
        with patch.object(subject, 'MAX_MANIFEST', 2), self.assertRaises(subject.InventoryRejected):
            subject._catalogue(source_files(), 'worker', '0.9.0')
        with patch.object(subject, 'MAX_FILES', 1), self.assertRaises(subject.InventoryRejected):
            subject._catalogue(source_files(), 'worker', '0.9.0')

    def test_secret_shaped_manifest_names_are_never_reported(self):
        inert_name = 'ghp_' + 'a' * 36
        for declaration in ('[dependencies]\n' + inert_name + '="1"\n',
                            '[[bin]]\nname="' + inert_name + '"\n'):
            files = source_files(); files['Cargo.toml'] += declaration.encode()
            with self.subTest(kind=declaration.splitlines()[0]), self.assertRaises(subject.InventoryRejected):
                subject._catalogue(files, 'worker', '0.9.0')

    def test_existing_archive_parser_blocks_links_traversal_config_duplicates_and_collisions(self):
        cases = []
        for kind in (tarfile.SYMTYPE, tarfile.LNKTYPE, tarfile.FIFOTYPE, tarfile.CHRTYPE):
            member = tarfile.TarInfo('worker-0.9.0/unsafe'); member.type = kind; member.linkname = 'src/lib.rs'
            cases.append([member])
        for path in ('worker-0.9.0/../escape', 'worker-0.9.0/.cargo/config.toml',
                     'worker-0.9.0/.git/config', 'other-0.9.0/file', 'worker-0.9.0/src/lib.rs',
                     'worker-0.9.0/src/lib.rs/child'):
            member = tarfile.TarInfo(path); member.size = 1; cases.append([member])
        for members in cases:
            with self.subTest(path=members[0].name, kind=members[0].type), \
                 patch('tarfile.TarFile.extractall') as extract, patch('subprocess.run') as process:
                with self.assertRaises(ValueError): subject._unpack(archive(source_files(), extra=members), 'worker-0.9.0')
                extract.assert_not_called(); process.assert_not_called()
        from dependency_install import InstallRejected
        with patch('dependency_install.MAX_TOTAL_BYTES', 512), self.assertRaises(InstallRejected):
            subject._unpack(archive(source_files()), 'worker-0.9.0')
        with patch('dependency_install.MAX_FILES', 1), self.assertRaises(InstallRejected):
            subject._unpack(archive(source_files()), 'worker-0.9.0')


if __name__ == '__main__':
    unittest.main()
