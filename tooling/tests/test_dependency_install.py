"""Disposable packages exercise the same install function used by the CLI."""
import base64
from datetime import datetime, timezone, timedelta
from email.message import Message
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_install import InstallRejected, install_locked
from dependency_registry import RegistryRejected, fetch_npm_declared_package, fetch_cargo_declared_package

NOW = datetime.now(timezone.utc)
OLD = (NOW - timedelta(hours=48)).isoformat()
YOUNG = (NOW - timedelta(hours=47, minutes=59)).isoformat()


def archive(files, prefix):
    body = io.BytesIO()
    with tarfile.open(fileobj=body, mode='w:gz') as tar:
        for path, content in sorted(files.items()):
            info = tarfile.TarInfo(prefix + '/' + path)
            info.size = len(content)
            tar.addfile(info, io.BytesIO(content))
    return body.getvalue()


class Fixture:
    def __init__(self, base, ecosystem):
        self.project = base / 'input'
        self.project.mkdir()
        self.ecosystem = ecosystem
        self.payload = b'Only these verified fixture bytes may be installed.\n'
        self.artifacts, self.documents = {}, {}
        names = ('fixture-parent', 'fixture-leaf')
        for name in names:
            deps = {'fixture-leaf': '1.0.0'} if name == 'fixture-parent' else {}
            if ecosystem == 'npm':
                manifest = {'name': name, 'version': '1.0.0', 'dependencies': deps,
                            'scripts': {'install': 'node -e "require(\'fs\').writeFileSync(\'EXECUTED\',\'bad\')"'}}
                body = archive({'package.json': json.dumps(manifest).encode(), 'payload.txt': self.payload}, 'package')
                integrity = 'sha512-' + base64.b64encode(hashlib.sha512(body).digest()).decode()
                url = f'https://registry.npmjs.org/{name}/-/{name}-1.0.0.tgz'
                document = {'name': name, 'versions': {'1.0.0': dict(manifest, dist={'tarball': url, 'integrity': integrity})},
                            'time': {'1.0.0': OLD}}
                self.documents['https://registry.npmjs.org/' + name] = document
            else:
                manifest = f'[package]\nname="{name}"\nversion="1.0.0"\nedition="2021"\n'
                if deps:
                    manifest += '[dependencies]\nfixture-leaf="=1.0.0"\n'
                body = archive({'Cargo.toml': manifest.encode(), 'src/lib.rs': b'pub fn fixture() {}\n',
                                'build.rs': b'compile_error!("Package code must never execute");\n',
                                'payload.txt': self.payload}, name + '-1.0.0')
                integrity = hashlib.sha256(body).hexdigest()
                url = f'https://static.crates.io/crates/{name}/{name}-1.0.0.crate'
                endpoint = f'https://crates.io/api/v1/crates/{name}/1.0.0'
                self.documents[endpoint] = {'version': {'id': 42, 'crate': name, 'num': '1.0.0', 'yanked': False,
                    'created_at': OLD, 'checksum': integrity, 'features': {}}}
                self.documents[endpoint + '/dependencies'] = {'dependencies': [
                    {'id': 7, 'version_id': 42, 'crate_id': child, 'req': '=' + version,
                     'kind': 'normal', 'optional': False, 'default_features': True, 'features': [],
                     'target': None, 'downloads': 0} for child, version in deps.items()]}
            self.artifacts[url] = body
        if ecosystem == 'npm':
            root = {'name': 'fixture-root', 'version': '1.0.0', 'dependencies': {'fixture-parent': '1.0.0'}}
            packages = {'': root}
            for name in names:
                doc = self.documents['https://registry.npmjs.org/' + name]['versions']['1.0.0']
                packages['node_modules/' + name] = {'version': '1.0.0', 'resolved': doc['dist']['tarball'],
                    'integrity': doc['dist']['integrity'], 'dependencies': doc['dependencies'], 'hasInstallScript': True}
            self.manifest = json.dumps(root).encode()
            self.lock = json.dumps({'name': 'fixture-root', 'version': '1.0.0', 'lockfileVersion': 3, 'packages': packages}).encode()
            self.manifest_name, self.lock_name = 'package.json', 'package-lock.json'
        else:
            self.manifest = b'[package]\nname="fixture-root"\nversion="1.0.0"\nedition="2021"\n[dependencies]\nfixture-parent="=1.0.0"\n'
            lock = 'version=3\n[[package]]\nname="fixture-root"\nversion="1.0.0"\ndependencies=["fixture-parent"]\n'
            for name in names:
                doc = self.documents[f'https://crates.io/api/v1/crates/{name}/1.0.0']['version']
                lock += f'[[package]]\nname="{name}"\nversion="1.0.0"\nsource="registry+https://github.com/rust-lang/crates.io-index"\nchecksum="{doc["checksum"]}"\n'
                if name == 'fixture-parent':
                    lock += 'dependencies=["fixture-leaf"]\n'
            self.lock = lock.encode()
            self.manifest_name, self.lock_name = 'Cargo.toml', 'Cargo.lock'
        (self.project / self.manifest_name).write_bytes(self.manifest)
        (self.project / self.lock_name).write_bytes(self.lock)

    def replace_archive(self, name, body):
        url = next(url for url in self.artifacts if '/' + name + '/' in url)
        self.artifacts[url] = body
        if self.ecosystem == 'npm':
            digest = 'sha512-' + base64.b64encode(hashlib.sha512(body).digest()).decode()
            self.documents['https://registry.npmjs.org/' + name]['versions']['1.0.0']['dist']['integrity'] = digest
            lock = json.loads(self.lock); lock['packages']['node_modules/' + name]['integrity'] = digest
            self.lock = json.dumps(lock).encode()
        else:
            record = self.documents[f'https://crates.io/api/v1/crates/{name}/1.0.0']['version']
            old = record['checksum']; record['checksum'] = hashlib.sha256(body).hexdigest()
            self.lock = self.lock.replace(old.encode(), record['checksum'].encode())
        (self.project / self.lock_name).write_bytes(self.lock)

    def lookup(self, ecosystem, name, version):
        with patch('dependency_registry._read_document', side_effect=lambda url: self.documents[url]):
            fn = fetch_npm_declared_package if ecosystem == 'npm' else fetch_cargo_declared_package
            return fn(name, version, clock=lambda: NOW)

    def install(self, destination):
        return install_locked(self.ecosystem, self.project, destination,
            manifest_sha256=hashlib.sha256(self.manifest).hexdigest(),
            lock_sha256=hashlib.sha256(self.lock).hexdigest())

    def seams(self):
        return (patch('dependency_install.fetch_package', side_effect=self.lookup),
                patch('dependency_install.download_artifact', side_effect=lambda url: self.artifacts[url]))


class GateTests(unittest.TestCase):
    def test_negative_inputs_stop_before_any_installer_process(self):
        for ecosystem in ('npm', 'cargo'):
            for mutation in ('manifest', 'lock', 'bytes', 'missing', 'young', 'transitive'):
                with self.subTest(ecosystem=ecosystem, mutation=mutation), tempfile.TemporaryDirectory() as tmp:
                    base = Path(tmp); fixture = Fixture(base, ecosystem)
                    if mutation in ('manifest', 'lock'):
                        path = fixture.project / (fixture.manifest_name if mutation == 'manifest' else fixture.lock_name)
                        path.write_bytes(path.read_bytes() + b'\n')
                    if mutation == 'bytes':
                        key = next(iter(fixture.artifacts)); fixture.artifacts[key] += b'corrupt'
                    if mutation == 'missing': fixture.documents.clear()
                    if mutation == 'young':
                        for url, doc in fixture.documents.items():
                            if ecosystem == 'npm': doc['time']['1.0.0'] = YOUNG
                            elif 'version' in doc: doc['version']['created_at'] = YOUNG
                    if mutation == 'transitive':
                        if ecosystem == 'npm':
                            fixture.documents['https://registry.npmjs.org/fixture-parent']['versions']['1.0.0']['dependencies'] = {}
                        else: fixture.documents['https://crates.io/api/v1/crates/fixture-parent/1.0.0/dependencies']['dependencies'] = []
                    metadata, artifacts = fixture.seams()
                    with metadata, artifacts as downloaded, patch('dependency_install.subprocess.run') as process:
                        with self.assertRaises(InstallRejected): fixture.install(base / 'result')
                        process.assert_not_called()
                    if mutation in ('manifest', 'lock', 'missing', 'young', 'transitive'):
                        downloaded.assert_not_called()
                    self.assertFalse((base / 'result').exists())

    def test_archive_extension_metadata_is_bounded_before_tar_parsing(self):
        from dependency_install import _unpack
        body = io.BytesIO()
        with tarfile.open(fileobj=body, mode='w:gz', format=tarfile.PAX_FORMAT) as tar:
            info = tarfile.TarInfo('package/package.json')
            info.pax_headers = {'comment': 'a' * 20000}; info.size = 2
            tar.addfile(info, io.BytesIO(b'{}'))
        with patch('dependency_install.MAX_TOTAL_BYTES', 1024):
            with self.assertRaises(InstallRejected): _unpack(body.getvalue(), 'package')

    def test_malformed_embedded_cargo_dependencies_reject_cleanly(self):
        from dependency_graph import read_cargo_exact_pins, GraphRejected
        with self.assertRaises(GraphRejected): read_cargo_exact_pins({'dependencies': []})

    def test_unsafe_archive_members_and_hidden_packages_reject(self):
        from dependency_install import _unpack
        for name, kind in [('package/../escape', tarfile.REGTYPE),
                           ('/absolute', tarfile.REGTYPE),
                           ('package/node_modules/unchecked/index.js', tarfile.REGTYPE),
                           ('package/.cargo/config.toml', tarfile.REGTYPE),
                           ('package/.cargo-checksum.json', tarfile.REGTYPE),
                           ('package/link', tarfile.SYMTYPE), ('package/link', tarfile.LNKTYPE),
                           ('package/pipe', tarfile.FIFOTYPE)]:
            with self.subTest(name=name, kind=kind):
                body = io.BytesIO()
                with tarfile.open(fileobj=body, mode='w:gz') as tar:
                    info = tarfile.TarInfo(name); info.type = kind; info.size = 0
                    tar.addfile(info, io.BytesIO(b''))
                with self.assertRaises(InstallRejected): _unpack(body.getvalue(), 'package')

    def test_native_result_cannot_add_change_or_omit_package_files(self):
        from dependency_install import _verify_files
        for mutation in ('extra', 'changed', 'missing', 'symlink'):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp); (root / 'payload').write_bytes(b'verified')
                if mutation == 'extra': (root / 'unchecked').write_bytes(b'code')
                if mutation == 'changed': (root / 'payload').write_bytes(b'changed')
                if mutation == 'missing': (root / 'payload').unlink()
                if mutation == 'symlink': (root / 'link').symlink_to('payload')
                with self.assertRaises(InstallRejected): _verify_files(root, {'payload': b'verified'})

    def test_artifact_transport_checks_before_admitting_body(self):
        from dependency_install import download_artifact
        url = 'https://registry.npmjs.org/fixture-leaf/-/fixture-leaf-1.0.0.tgz'
        for mutation in ('valid', 'redirect', 'status', 'encoding', 'large', 'truncated'):
            with self.subTest(mutation=mutation):
                response = Mock(); response.status = 200; response.geturl.return_value = url
                response.headers = Message(); response.headers['Content-Length'] = '3'
                response.read.return_value = b'abc'
                response.__enter__ = Mock(return_value=response); response.__exit__ = Mock(return_value=False)
                if mutation == 'redirect': response.geturl.return_value = 'https://invalid.example/archive'
                if mutation == 'status': response.status = 302
                if mutation == 'encoding': response.headers['Content-Encoding'] = 'gzip'
                if mutation in ('large', 'truncated'):
                    response.headers.replace_header('Content-Length', '999999999' if mutation == 'large' else '4')
                opener = Mock(); opener.open.return_value = response
                with patch('dependency_install.build_opener', return_value=opener):
                    if mutation == 'valid': self.assertEqual(download_artifact(url), b'abc')
                    else:
                        with self.assertRaises(InstallRejected): download_artifact(url)
                    request = opener.open.call_args.args[0]
                    self.assertEqual(request.full_url, url)
                    self.assertEqual(request.headers['Accept-encoding'], 'identity')

    def test_valid_hash_cannot_authorize_unsafe_or_mismatched_archive(self):
        for ecosystem in ('npm', 'cargo'):
            for mutation in ('hidden', 'traversal', 'identity', 'declarations', 'missing-manifest'):
                with self.subTest(ecosystem=ecosystem, mutation=mutation), tempfile.TemporaryDirectory() as tmp:
                    base = Path(tmp); fixture = Fixture(base, ecosystem); name = 'fixture-leaf'
                    prefix = 'package' if ecosystem == 'npm' else name + '-1.0.0'
                    if ecosystem == 'npm':
                        document = {'name': name, 'version': '1.0.0'}
                        if mutation == 'identity': document['name'] = 'unchecked'
                        if mutation == 'declarations': document['dependencies'] = {'unchecked': '1.0.0'}
                        files = {'package.json': json.dumps(document).encode()}
                    else:
                        text = '[package]\nname="' + (name if mutation != 'identity' else 'unchecked') + '"\nversion="1.0.0"\n'
                        if mutation == 'declarations': text = 'dependencies=[]\n' + text
                        files = {'Cargo.toml': text.encode(), 'src/lib.rs': b''}
                    if mutation == 'hidden': files['node_modules/unchecked/index.js'] = b'code'
                    if mutation == 'traversal': files['../escape'] = b'code'
                    if mutation == 'missing-manifest': files.pop('package.json' if ecosystem == 'npm' else 'Cargo.toml')
                    fixture.replace_archive(name, archive(files, prefix))
                    metadata, artifacts = fixture.seams()
                    with metadata, artifacts, patch('dependency_install.subprocess.run') as process:
                        with self.assertRaises(InstallRejected): fixture.install(base / 'result')
                        process.assert_not_called()
                    self.assertFalse((base / 'result').exists())

    def test_missing_hash_evidence_stops_before_metadata_or_process(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp); fixture = Fixture(base, 'npm')
            with patch('dependency_install.fetch_package') as lookup, patch('dependency_install.subprocess.run') as process:
                with self.assertRaises(InstallRejected):
                    install_locked('npm', fixture.project, base / 'result', manifest_sha256=None, lock_sha256=None)
                lookup.assert_not_called(); process.assert_not_called()


class NativeTests(unittest.TestCase):
    """Explicit runner fails when a requested native tool is missing; no silent skip."""
    def run_native(self, ecosystem):
        self.assertIsNotNone(shutil.which('npm' if ecosystem == 'npm' else 'cargo'))
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp); fixture = Fixture(base, ecosystem)
            metadata, artifacts = fixture.seams()
            poison = {'NODE_OPTIONS': '--invalid-fixture-option', 'npm_config_registry': 'https://invalid.example',
                      'CARGO_HOME': '/invalid-fixture-home', 'RUSTC_WRAPPER': '/invalid-fixture-wrapper',
                      'RUSTFLAGS': '--invalid-fixture-option', 'GH_TOKEN': 'synthetic-not-a-credential'}
            (fixture.project / '.npmrc').write_text('registry=https://invalid.example\n')
            (fixture.project / '.cargo').mkdir()
            (fixture.project / '.cargo/config.toml').write_text('[build]\nrustc-wrapper="/invalid-fixture-wrapper"\n')
            with metadata, artifacts, patch.dict(os.environ, poison):
                reports = [fixture.install(base / name) for name in ('first', 'second')]
            self.assertEqual(reports[0]['manifest_sha256'], reports[1]['manifest_sha256'])
            self.assertEqual(reports[0]['lock_sha256'], reports[1]['lock_sha256'])
            self.assertEqual(reports[0]['artifacts'], reports[1]['artifacts'])
            for result in ('first', 'second'):
                root = base / result
                self.assertEqual((root / fixture.lock_name).read_bytes(), fixture.lock)
                for name in ('fixture-parent', 'fixture-leaf'):
                    location = root / ('node_modules/' + name if ecosystem == 'npm' else 'vendor/' + name + '-1.0.0')
                    self.assertEqual((location / 'payload.txt').read_bytes(), fixture.payload)
                self.assertFalse(list(root.rglob('EXECUTED')))
            print('NATIVE PASS:', ecosystem, json.dumps(reports[0], sort_keys=True))

    def test_npm(self): self.run_native('npm')
    def test_cargo(self): self.run_native('cargo')


# Ordinary discovery runs fail-closed tests; native tools are an explicit CI/local step.
# Export only GateTests during discovery; use the script below for NativeTests.
def load_tests(loader, tests, pattern):
    return loader.loadTestsFromTestCase(GateTests)


if __name__ == '__main__':
    names = sys.argv[1:] or ['npm', 'cargo']
    if not set(names) <= {'npm', 'cargo'}: raise SystemExit('Choose npm and/or cargo')
    suite = unittest.TestSuite(NativeTests('test_' + name) for name in names)
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
