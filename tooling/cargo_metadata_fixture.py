"""Qualify one provided Cargo generate-lockfile operation using synthetic metadata."""
import argparse
from datetime import datetime, timedelta, timezone
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import platform
import re
import stat
import tempfile
import threading
import tomllib
from urllib.parse import urlsplit

from native_process import NativeProcessRejected, run_captured
from cargo_sparse_metadata import filter_recent_index
from dependency_metadata import validate_check_clock

SOURCE = 'registry+https://github.com/rust-lang/crates.io-index'
NAMES = tuple('metadata-fixture-' + suffix for suffix in
              ('build', 'dev', 'leaf', 'optional', 'parent', 'target'))
CHECKSUMS = {name: hashlib.sha256(('synthetic checksum: ' + name).encode()).hexdigest()
             for name in NAMES}
MAX_BYTES = 65536
MAX_REQUESTS = 64
MAX_RESPONSE = 16384
MAX_TOTAL_RESPONSE = 131072
ROOT = 'metadata-fixture-root'
MANIFEST = b'''[package]
name = "metadata-fixture-root"
version = "0.0.0"
edition = "2021"
[dependencies]
metadata-fixture-parent = { version = "=1.0.0", features = ["enabled"] }
metadata-fixture-optional = { version = "=1.0.0", optional = true }
[dev-dependencies]
metadata-fixture-dev = "=1.0.0"
[target.'cfg(windows)'.dependencies]
metadata-fixture-target = "=1.0.0"
[features]
default = ["dep:metadata-fixture-optional"]
'''


class FixtureRejected(ValueError):
    """No qualification evidence may be issued for this operation."""


def _require(condition, message):
    if not condition:
        raise FixtureRejected(message)


def _index_path(name):
    return '/index/' + name[:2] + '/' + name[2:4] + '/' + name


def _dependency(name, requirement, kind='normal'):
    return {'name': name, 'req': requirement, 'features': [], 'optional': False,
            'default_features': True, 'target': None, 'kind': kind, 'registry': None}


def _documents(origin):
    documents = {'/index/config.json': json.dumps(
        {'dl': origin + '/artifacts', 'api': origin + '/api'}).encode()}
    for name in NAMES:
        versions = ('1.0.0', '1.1.0') if name.endswith('-leaf') else ('1.0.0',)
        entries = []
        for version in versions:
            deps = ([_dependency('metadata-fixture-leaf', '^1.0'),
                     _dependency('metadata-fixture-build', '=1.0.0', 'build')]
                    if name.endswith('-parent') else [])
            entries.append(json.dumps({'name': name, 'vers': version, 'deps': deps,
                'cksum': CHECKSUMS[name], 'features': {'enabled': []} if deps else {},
                'yanked': False, 'links': None}))
        documents[_index_path(name)] = ('\n'.join(entries) + '\n').encode()
    _require(all(len(body) <= MAX_RESPONSE for body in documents.values()), 'Fixture response exceeds bound')
    return documents


class _Handler(BaseHTTPRequestHandler):
    timeout = 2
    protocol_version = 'HTTP/1.0'

    def log_message(self, *args):
        pass  # Never echo request-controlled text.

    def parse_request(self):
        if not super().parse_request():
            self.server.fixture.failed = True
            return False
        return True

    def do_GET(self):
        self._respond()

    do_CONNECT = do_POST = do_PUT = do_DELETE = do_HEAD = do_OPTIONS = do_PATCH = do_GET

    def _respond(self):
        fixture = self.server.fixture
        fixture.requests += 1
        try:
            parsed = urlsplit(self.path)
        except ValueError:
            self.send_error(403)
            return
        path = parsed.path
        if path.startswith('/artifacts'):
            fixture.artifact_requests += 1
        allowed = (self.command == 'GET' and len(self.raw_requestline) <= 2048
                   and sum(len(key) + len(value) for key, value in self.headers.items()) <= 8192
                   and self.headers.get_all('Host') == [f'127.0.0.1:{fixture.port}']
                   and not self.headers.get('Transfer-Encoding')
                   and self.headers.get('Content-Length', '0') == '0'
                   and not self.headers.get('Authorization') and not self.headers.get('Proxy-Authorization')
                   and not parsed.query and not parsed.fragment
                   and ((not parsed.scheme and not parsed.netloc and self.path.startswith('/'))
                        or parsed.scheme == 'http' and parsed.netloc == f'127.0.0.1:{fixture.port}')
                   and fixture.requests <= MAX_REQUESTS and path in fixture.documents)
        body = fixture.documents[path] if allowed else b''
        allowed = allowed and fixture.response_bytes + len(body) <= MAX_TOTAL_RESPONSE
        if not allowed:
            fixture.failed = True
            body = b''
        else:
            fixture.paths.add(path)
        fixture.response_bytes += len(body)
        self.send_response(200 if allowed else 403)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Content-Type', 'application/json')
        self.send_header('Connection', 'close')
        self.end_headers()
        try:
            self.wfile.write(body)
        except OSError:
            fixture.failed = True
        self.close_connection = True

    def send_error(self, code, message=None, explain=None):
        self.server.fixture.failed = True
        self.send_response(403)
        self.send_header('Content-Length', '0')
        self.send_header('Connection', 'close')
        self.end_headers()
        self.close_connection = True


class SparseFixture:
    """Fixed loopback HTTP metadata/sink; never forwards a request or serves archives."""

    def __enter__(self):
        self.requests = self.artifact_requests = self.response_bytes = 0
        self.failed = False
        self.paths = set()
        # Avoid cloud-reserved port even if an OS ephemeral range includes it.
        for unused in range(16):
            self.server = HTTPServer(('127.0.0.1', 0), _Handler, bind_and_activate=True)
            self.port = self.server.server_port
            if self.port != 50002:
                break
            self.server.server_close()
        else:
            raise FixtureRejected('Unreserved loopback port unavailable')
        self.server.fixture = self
        self.origin = f'http://127.0.0.1:{self.port}'
        self.documents = _documents(self.origin)
        self.thread = threading.Thread(target=self.server.serve_forever,
                                       kwargs={'poll_interval': 0.05}, daemon=True)
        self.thread.start()
        return self

    def check(self):
        _require(not self.failed and self.artifact_requests == 0,
                 'Fixture observed a forbidden or excessive HTTP request')
        return {'requests': self.requests, 'artifact_requests': self.artifact_requests,
                'response_bytes': self.response_bytes, 'paths': sorted(self.paths)}

    def __exit__(self, *args):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        _require(not self.thread.is_alive(), 'Fixture server cleanup failed')


def validate_lock(body, *, leaf_version='1.1.0'):
    """Accept only the exact synthetic lock inventory and dependency edges."""
    try:
        _require(leaf_version in ('1.1.0', '1.0.0'), 'Unsupported synthetic leaf version')
        _require(isinstance(body, bytes) and len(body) <= MAX_BYTES, 'Lock exceeds bound')
        document = tomllib.loads(body.decode('utf-8'))
        _require(set(document) == {'version', 'package'} and document['version'] in (3, 4),
                 'Unexpected lock format')
        packages = document['package']
        expected_edges = {ROOT: {'metadata-fixture-' + suffix for suffix in
                                ('dev', 'optional', 'parent', 'target')},
                          'metadata-fixture-parent': {'metadata-fixture-build', 'metadata-fixture-leaf'}}
        _require(isinstance(packages, list) and len(packages) == 7, 'Unexpected lock inventory')
        seen = set()
        for package in packages:
            name = package['name']
            _require(name not in seen and name in (*NAMES, ROOT), 'Unexpected lock identity')
            seen.add(name)
            expected = {'name': name, 'version': '0.0.0' if name == ROOT else
                        (leaf_version if name.endswith('-leaf') else '1.0.0')}
            if name != ROOT:
                expected.update(source=SOURCE, checksum=CHECKSUMS[name])
            edges = expected_edges.get(name, set())
            if edges:
                expected['dependencies'] = sorted(edges)
            _require(package == expected, 'Unexpected lock version, source, checksum or edges')
        return sorted(seen)
    except FixtureRejected:
        raise
    except (UnicodeError, ValueError, KeyError, TypeError):
        raise FixtureRejected('Malformed synthetic lock') from None


def _tools(cargo, rustc):
    found = {}
    for name, supplied in (('cargo', cargo), ('rustc', rustc)):
        path = Path(supplied)
        _require(path.is_absolute() and path == path.resolve(strict=True) and path.name == name,
                 'Explicit absolute physical tool path required: ' + name)
        _require(stat.S_ISREG(path.stat().st_mode) and os.access(path, os.X_OK),
                 'Physical executable required: ' + name)
        with path.open('rb') as stream:
            _require(stream.read(4) == b'\x7fELF', 'Physical Linux tool binary required: ' + name)
        rustup = path.parent / 'rustup'
        _require(not rustup.exists() or not path.samefile(rustup), 'Rustup shim rejected')
        found[name] = path
    _require(found['cargo'].parent == found['rustc'].parent
             and not found['cargo'].samefile(found['rustc']), 'Mixed or shim tools rejected')
    return found


def _run(command, work, env):
    try:
        return run_captured(command, cwd=work, env=env, timeout=60, max_output_bytes=MAX_BYTES)
    except NativeProcessRejected as error:
        raise FixtureRejected('Native fixture command rejected: ' + error.reason) from None


def _read(path):
    _require(path.is_file() and not path.is_symlink(), 'Missing regular fixture input/output')
    with path.open('rb') as stream:
        body = stream.read(MAX_BYTES + 1)
    _require(len(body) <= MAX_BYTES, 'Fixture input/output exceeds bound')
    return body


def _fingerprint(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def _age_filtered_leaf(body, checked):
    """Fixed synthetic leaf hints use observed canonical index timestamp shape."""
    checked = validate_check_clock(checked)
    rows = [json.loads(line) for line in body.splitlines()]
    for row in rows:
        published = checked - timedelta(hours=49 if row['vers'] == '1.0.0' else 1)
        row['pubtime'] = published.isoformat(timespec='seconds').replace('+00:00', 'Z')
    original = b''.join((json.dumps(row) + '\n').encode() for row in rows)
    return filter_recent_index(original, 'metadata-fixture-leaf', checked)


def _qualify(cargo, rustc, *, age_filter):
    """Explicit native proof only; does not authorize any real SDK graph resolution."""
    try:
        _require(platform.system() == 'Linux', 'Only provided physical Linux tools are supported')
        tools = _tools(cargo, rustc)  # Reject unsafe paths before server or process startup.
        fingerprints = {name: _fingerprint(path) for name, path in tools.items()}
        with tempfile.TemporaryDirectory(prefix='dm-cargo-metadata-') as temp:
            base = Path(temp); work = base / 'project'; work.mkdir()
            for ancestor in (work, *work.parents):
                _require(not (ancestor / 'Cargo.toml').exists()
                         and not any((ancestor / '.cargo' / name).exists()
                                     or (ancestor / '.cargo' / name).is_symlink()
                                     for name in ('config', 'config.toml')),
                         'Ancestor Cargo configuration rejected')
            home = base / 'home'; home.mkdir(); cargo_home = base / 'cargo-home'; cargo_home.mkdir()
            with SparseFixture() as fixture:
                excluded = []
                if age_filter:
                    checked = datetime.now(timezone.utc)
                    index_path = _index_path('metadata-fixture-leaf')
                    filtered, rejected = _age_filtered_leaf(fixture.documents[index_path], checked)
                    excluded = [row['version'] for row in rejected]
                    _require(excluded == ['1.1.0'] and len(filtered) <= MAX_RESPONSE, 'Synthetic filter mismatch')
                    fixture.documents[index_path] = filtered
                config = ('[source.crates-io]\nreplace-with = "fixture"\n[source.fixture]\n'
                          f'registry = "sparse+{fixture.origin}/index/"\n'
                          '[http]\n' + f'proxy = "{fixture.origin}"\n'
                          'timeout = 5\n[net]\nretry = 0\n').encode()
                inputs = {'Cargo.toml': MANIFEST, 'src/lib.rs': b'// First-party fixture.\n',
                          'build.rs': b'fn main() { std::fs::write("EXECUTED", "unexpected").unwrap(); }\n',
                          '.cargo/config.toml': config}
                for name, body in inputs.items():
                    destination = work / name; destination.parent.mkdir(parents=True, exist_ok=True)
                    destination.write_bytes(body)
                env = {'PATH': str(tools['cargo'].parent) + os.pathsep + os.defpath,
                       'HOME': str(home), 'CARGO_HOME': str(cargo_home), 'RUSTC': str(tools['rustc']),
                       'CARGO_TARGET_DIR': str(base / 'target'), 'TMPDIR': temp, 'LANG': 'C.UTF-8',
                       'CARGO_HTTP_PROXY': fixture.origin, 'HTTP_PROXY': fixture.origin,
                       'HTTPS_PROXY': fixture.origin, 'ALL_PROXY': fixture.origin,
                       'http_proxy': fixture.origin, 'https_proxy': fixture.origin,
                       'all_proxy': fixture.origin, 'NO_PROXY': '', 'no_proxy': ''}
                versions = {name: _run([str(path), '--version'], work, env) for name, path in tools.items()}
                _require(all(isinstance(value, str) and re.fullmatch(name + r' \d+\.\d+\.\d+[^\n]*', value)
                             for name, value in versions.items()), 'Malformed native version output')
                try:
                    _run([str(tools['cargo']), 'generate-lockfile', '--manifest-path', str(work / 'Cargo.toml')], work, env)
                finally:
                    fixture.check()
                leaf_version = '1.0.0' if age_filter else '1.1.0'
                packages = validate_lock(_read(work / 'Cargo.lock'), leaf_version=leaf_version)
                _require(all(_read(work / name) == body for name, body in inputs.items()), 'Fixture inputs changed')
                actual = {path.relative_to(work).as_posix() for path in work.rglob('*') if not path.is_dir()}
                _require(actual == set(inputs) | {'Cargo.lock'} and not any(path.is_symlink() for path in work.rglob('*')),
                         'Unexpected execution or output in fixture project')
                _require(not (base / 'target').exists()
                         and not any((cargo_home / 'registry' / name).exists() for name in ('cache', 'src'))
                         and not any(cargo_home.rglob('*.crate')), 'Artifact acquisition or build output detected')
                http = fixture.check()
                _require(set(http['paths']) == set(fixture.documents), 'Incomplete synthetic index observation')
                _require(all(_fingerprint(path) == fingerprints[name] for name, path in tools.items()),
                         'Provided tool bytes changed during qualification')
                profile = ('synthetic-cargo-generate-lockfile-age-filtered-only' if age_filter
                           else 'synthetic-cargo-generate-lockfile-only')
                return {'profile': profile, 'versions': versions,
                        'leaf_version': leaf_version, 'excluded_versions': excluded,
                        'tools': fingerprints,
                        'packages': packages, 'lock_sha256': hashlib.sha256(_read(work / 'Cargo.lock')).hexdigest(),
                        'http': http, 'build_marker_absent': True}
    except FixtureRejected:
        raise
    except (OSError, ValueError, TypeError):
        raise FixtureRejected('Provided physical tool or fixture unavailable') from None


def qualify(cargo, rustc):
    """Original fixed unfiltered case; not general SDK resolution authority."""
    return _qualify(cargo, rustc, age_filter=False)


def qualify_age_filtered(cargo, rustc):
    """Separate fixed case: provided Cargo must select older leaf after pruning."""
    return _qualify(cargo, rustc, age_filter=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cargo', required=True, type=Path)
    parser.add_argument('--rustc', required=True, type=Path)
    args = parser.parse_args()
    try:
        report = qualify(args.cargo, args.rustc)
    except FixtureRejected as error:
        print('BLOCKED: ' + str(error))
        return 1
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
