"""Observe a fixed SDK lock and metadata; never acquire or execute its packages."""
import argparse
from datetime import datetime, timezone
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import platform
import re
import tempfile
import threading
import time
import tomllib
from urllib.parse import urlsplit

from cargo_metadata_fixture import _tools, _fingerprint, qualify_age_filtered as qualify, FixtureRejected
from cargo_sparse_metadata import (read_document, read_index, index_endpoint,
                                   correlate_candidate, SparseRejected, index_byte_limit, filter_recent_index)
from dependency_json import loads as read_json
from dependency_metadata import validate_exact_candidate, validate_check_clock
from dependency_registry import metadata_endpoint
from native_process import run_captured, NativeProcessRejected

ROOT = 'dm-worker-metadata-candidate'
PINS = {'worker': '0.9.0', 'worker-macros': '0.9.0'}
SOURCE = 'registry+https://github.com/rust-lang/crates.io-index'
MAX_PACKAGES = 192
MAX_REQUESTS = 384
MAX_INDEX_TOTAL = 64 * 1024 * 1024
MAX_SERVED = 128 * 1024 * 1024
MAX_LOCK = 1024 * 1024
MAX_REPORT = 8 * 1024 * 1024
BUDGET = 240
TOOL_HASHES = {'cargo': 'f5feea24962b670205ff7e8d9d465e4a2444f8e5b741beb063d3060d09c40f7f',
              'rustc': '4b5fa0c9e8728ad557ac46724cfeee63b8e5849dd3c3e93f9f21ff32967730df'}
MANIFEST = (f'[package]\nname="{ROOT}"\nversion="0.0.0"\nedition="2021"\n'
            '[dependencies]\nworker="=0.9.0"\nworker-macros="=0.9.0"\n').encode()
WORKSPACE_API = 'dungeon-mastery-api'
WORKSPACE_CORE = 'dungeon-mastery-domain'
WORKSPACE_MANIFESTS = {
    'Cargo.toml': b'[workspace]\nmembers = ["apps/api", "crates/domain"]\nresolver = "2"\n',
    'crates/domain/Cargo.toml': b'[package]\nname = "dungeon-mastery-domain"\nversion = "0.0.0"\nedition = "2021"\n',
    'apps/api/Cargo.toml': b'[package]\nname = "dungeon-mastery-api"\nversion = "0.0.0"\nedition = "2021"\n'
        b'[lib]\ncrate-type = ["cdylib"]\n[dependencies]\n'
        b'dungeon-mastery-domain = { path = "../../crates/domain" }\n'
        b'worker = "=0.9.0"\nworker-macros = "=0.9.0"\n',
}
RESERVED = {22, 8000, 8001, 8080, 8081, 8082, 8083, 8085, 9222, 31460, 50002}


class GraphRejected(ValueError):
    """Only bounded first-party stage/identity diagnostics, never provider/native output."""


def _require(value, stage):
    if not value:
        raise GraphRejected('SDK metadata observation blocked: ' + stage)


def _remaining(deadline):
    value = deadline - time.monotonic()
    _require(value > 0, 'deadline')
    return value


def _check_index_sources(body, package):
    """Reject source-changing/unknown forms in ALL rows before Cargo receives bytes."""
    rows = read_index(body, package)
    fields = {'name', 'vers', 'deps', 'cksum', 'features', 'features2', 'yanked',
              'links', 'rust_version', 'v', 'pubtime'}
    dep_fields = {'name', 'package', 'req', 'kind', 'optional', 'default_features',
                  'features', 'target', 'registry'}
    for row in rows.values():
        _require(row.keys() <= fields and type(row.get('v', 1)) is int
                 and row.get('v', 1) in (1, 2), 'served index schema')
        _require(type(row.get('deps')) is list and len(row['deps']) <= 256, 'served index dependencies')
        for dep in row['deps']:
            _require(type(dep) is dict and dep.keys() <= dep_fields
                     and dep.get('registry') is None, 'served dependency source')
            index_endpoint(dep.get('name'))
            if dep.get('package') is not None:
                index_endpoint(dep['package'])


def parse_lock(body, *, workspace=False):
    """Structural Cargo observation, without reimplementing semver/feature resolution."""
    try:
        _require(type(workspace) is bool, 'workspace profile')
        root_name = WORKSPACE_API if workspace else ROOT
        local_names = {WORKSPACE_API, WORKSPACE_CORE} if workspace else {ROOT}
        root = (root_name, '0.0.0')
        _require(type(body) is bytes and len(body) <= MAX_LOCK, 'lock size')
        doc = tomllib.loads(body.decode('utf-8'))
        _require(doc.keys() == {'version', 'package'} and type(doc['version']) is int
                 and doc['version'] in (3, 4), 'lock format')
        rows = doc['package']; records = {}; by_name = {}
        _require(type(rows) is list and len(local_names) + 2 <= len(rows) <= MAX_PACKAGES + len(local_names), 'lock inventory')
        for row in rows:
            _require(type(row) is dict and row.keys() <= {'name', 'version', 'source', 'checksum', 'dependencies'}, 'lock schema')
            name, version = row['name'], row['version']
            index_endpoint(name); validate_exact_candidate(name, version)
            identity = (name, version)
            _require(identity not in records, 'duplicate lock identity')
            if name in local_names:
                expected_keys = {'name', 'version', 'dependencies'} if name == root_name else {'name', 'version'}
                _require(version == '0.0.0' and row.keys() == expected_keys, 'local identity')
                checksum = None
            else:
                checksum = row.get('checksum')
                _require(row.get('source') == SOURCE and type(checksum) is str
                         and re.fullmatch(r'[0-9a-f]{64}', checksum), 'registry source/checksum')
            refs = row.get('dependencies', [])
            _require(type(refs) is list and len(refs) <= MAX_PACKAGES, 'lock references')
            records[identity] = {'package': name, 'version': version, 'checksum': checksum, 'dependencies': refs}
            by_name.setdefault(name, []).append(identity)
        _require(root in records and all((n, '0.0.0') in records for n in local_names), 'local member missing')
        for identity, record in records.items():
            edges = []
            for ref in record['dependencies']:
                _require(type(ref) is str, 'reference syntax')
                parts = ref.split(' ')
                _require(len(parts) in (1, 2) and all(parts), 'reference syntax')
                matches = by_name.get(parts[0], [])
                if len(parts) == 2:
                    matches = [m for m in matches if m[1] == parts[1]]
                _require(len(matches) == 1 and matches[0] != identity
                         and matches[0] != root
                         and (matches[0][0] not in local_names or identity == root),
                         'missing/ambiguous/reversed local reference')
                edges.append(matches[0])
            _require(len(set(edges)) == len(edges), 'duplicate reference')
            record['dependencies'] = [{'package': n, 'version': v} for n, v in sorted(edges)]
        expected_pins = dict(PINS, **({WORKSPACE_CORE: '0.0.0'} if workspace else {}))
        _require({d['package']: d['version'] for d in records[root]['dependencies']} == expected_pins
                 and len(records[root]['dependencies']) == len(expected_pins), 'root pins')
        seen = set(); pending = [root]
        while pending:
            item = pending.pop()
            if item in seen:
                continue
            seen.add(item)
            pending.extend((d['package'], d['version']) for d in records[item]['dependencies'])
        _require(seen == records.keys(), 'unreachable package')
        return [records[key] for key in sorted(records)]
    except GraphRejected:
        raise
    except (ValueError, TypeError, KeyError, RecursionError):
        raise GraphRejected('SDK metadata observation blocked: malformed lock') from None


class _Handler(BaseHTTPRequestHandler):
    timeout = 2
    protocol_version = 'HTTP/1.0'

    def log_message(self, *args):
        pass

    def parse_request(self):
        if not super().parse_request():
            self.server.gateway.reject()
            return False
        return True

    def send_error(self, code, message=None, explain=None):
        self.server.gateway.reject()
        self._reply(False, b'')

    def _reply(self, allowed, body, media='text/plain'):
        self.send_response(200 if allowed else 403)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Content-Type', media)
        self.send_header('Connection', 'close')
        self.end_headers()
        try:
            self.wfile.write(body)
        except OSError:
            self.server.gateway.reject()
        self.close_connection = True

    def do_GET(self):
        gateway = self.server.gateway; gateway.requests += 1
        try:
            parsed = urlsplit(self.path)
            if parsed.path.startswith('/artifacts'):
                gateway.artifact_requests += 1
            allowed = (self.command == 'GET' and len(self.raw_requestline) <= 2048
                and sum(len(k) + len(v) for k, v in self.headers.items()) <= 8192
                and self.headers.get_all('Host') == [f'127.0.0.1:{gateway.port}']
                and self.headers.get_all('Transfer-Encoding') is None
                and self.headers.get_all('Content-Length') in (None, ['0'])
                and self.headers.get_all('Authorization') is None
                and self.headers.get_all('Proxy-Authorization') is None
                and not parsed.query and not parsed.fragment
                and ((not parsed.scheme and not parsed.netloc and self.path.startswith('/'))
                     or parsed.scheme == 'http' and parsed.netloc == f'127.0.0.1:{gateway.port}')
                and gateway.requests <= MAX_REQUESTS)
            _require(allowed, 'gateway request')
            body = gateway.document(parsed.path)
            _require(gateway.served_bytes + len(body) <= MAX_SERVED, 'served metadata budget')
            gateway.served_bytes += len(body)
            self._reply(True, body, 'application/json' if parsed.path == '/index/config.json' else 'text/plain')
        except (GraphRejected, SparseRejected, ValueError, OSError, TypeError):
            gateway.reject()
            self._reply(False, b'')

    do_CONNECT = do_POST = do_PUT = do_DELETE = do_HEAD = do_OPTIONS = do_PATCH = do_GET


class MetadataGateway:
    """Only loopback sparse routes mapped to canonical index reads, never archives."""

    def __init__(self, *, deadline=None):
        self.deadline = time.monotonic() + BUDGET if deadline is None else deadline
        self.indexes = {}; self.requests = self.artifact_requests = self.served_bytes = 0
        self.served_indexes = {}; self.pruned = []
        self.selection_time = validate_check_clock(datetime.now(timezone.utc))
        self.index_bytes = 0; self.failed = False; self.failure = 'request'; self.first_failure = None

    def reject(self):
        if not self.failed:
            self.first_failure = self.failure
        self.failed = True

    def __enter__(self):
        for unused in range(16):
            server = HTTPServer(('127.0.0.1', 0), _Handler)
            if server.server_port not in RESERVED:
                break
            server.server_close()
        else:
            raise GraphRejected('SDK metadata observation blocked: loopback port')
        self.server = server; self.port = server.server_port
        server.gateway = self; self.origin = f'http://127.0.0.1:{self.port}'
        self.thread = threading.Thread(target=server.serve_forever, kwargs={'poll_interval': 0.05}, daemon=True)
        self.thread.start(); return self

    def document(self, path):
        _remaining(self.deadline)
        if path == '/index/config.json':
            return json.dumps({'dl': self.origin + '/artifacts', 'api': self.origin + '/api'}).encode()
        package = path.rsplit('/', 1)[-1]
        endpoint = index_endpoint(package)
        _require(path == '/index/' + endpoint.removeprefix('https://index.crates.io/'), 'gateway path')
        if package not in self.indexes:
            _require(len(self.indexes) < MAX_PACKAGES
                     and self.index_bytes + index_byte_limit(package) <= MAX_INDEX_TOTAL, 'index metadata budget')
            self.failure = 'canonical index ' + package
            body = read_document(endpoint)
            _check_index_sources(body, package)
            served, excluded = filter_recent_index(body, package, self.selection_time)
            self.index_bytes += len(body); self.indexes[package] = body
            self.served_indexes[package] = served; self.pruned.extend(excluded)
        self.failure = 'request'
        return self.served_indexes[package]

    def check(self):
        _remaining(self.deadline)
        _require(not self.failed and self.artifact_requests == 0, 'gateway ' + (self.first_failure or self.failure))
        return {'requests': self.requests, 'artifact_requests': self.artifact_requests,
                'index_packages': len(self.indexes), 'index_bytes': self.index_bytes,
                'served_bytes': self.served_bytes, 'pruned_index_versions': self.pruned}

    def __exit__(self, *args):
        self.server.shutdown(); self.server.server_close(); self.thread.join(timeout=3)
        _require(not self.thread.is_alive(), 'gateway cleanup')


def _read_lock(path):
    _require(path.is_file() and not path.is_symlink(), 'lock output')
    with path.open('rb') as stream:
        body = stream.read(MAX_LOCK + 1)
    _require(len(body) <= MAX_LOCK, 'lock size')
    return body


def observe(cargo, rustc, *, workspace=False):
    """Explicit provided-tool observation; no cached proof or package execution role."""
    stage = 'provided tools'
    try:
        _require(type(workspace) is bool, 'workspace profile')
        local_names = {WORKSPACE_API, WORKSPACE_CORE} if workspace else {ROOT}
        manifest = WORKSPACE_MANIFESTS['Cargo.toml'] if workspace else MANIFEST
        manifest_hashes = {n: hashlib.sha256(b).hexdigest() for n, b in WORKSPACE_MANIFESTS.items()} if workspace else None
        deadline = time.monotonic() + BUDGET
        started = validate_check_clock(datetime.now(timezone.utc))
        _require(platform.system() == 'Linux', stage)
        tools = _tools(cargo, rustc)
        hashes = {name: _fingerprint(path) for name, path in tools.items()}
        _require(hashes == TOOL_HASHES, 'unreviewed provided tool bytes')
        stage = 'closed qualification'
        try:
            qualification = qualify(cargo, rustc)
        except FixtureRejected as error:
            # Only fixed diagnostic labels escape; never raw native/provider text.
            reason = {'Native fixture command rejected: exit': 'native exit',
                'Native fixture command rejected: output': 'native output bound',
                'Native fixture command rejected: unavailable': 'native unavailable',
                'Unexpected lock version, source, checksum or edges': 'lock mismatch',
                'Unexpected lock inventory': 'lock inventory',
                'Malformed synthetic lock': 'lock malformed',
                'Synthetic filter mismatch': 'filter mismatch',
                'Fixture observed a forbidden or excessive HTTP request': 'fixture HTTP',
                'Incomplete synthetic index observation': 'incomplete indexes',
                'Provided physical tool or fixture unavailable': 'fixture unavailable'
            }.get(str(error), 'unsupported qualification')
            raise GraphRejected('SDK metadata observation blocked: ' + stage + ': ' + reason) from None
        _require(qualification['tools'] == hashes
                 and qualification.get('profile') == 'synthetic-cargo-generate-lockfile-age-filtered-only'
                 and qualification.get('leaf_version') == '1.0.0'
                 and qualification.get('excluded_versions') == ['1.1.0'], stage)
        with tempfile.TemporaryDirectory(prefix='dm-sdk-metadata-') as temp:
            base = Path(temp); work = base / 'project'; work.mkdir()
            for ancestor in (work, *work.parents):
                _require(not (ancestor / 'Cargo.toml').exists()
                    and not any((ancestor / '.cargo' / name).exists() or (ancestor / '.cargo' / name).is_symlink()
                                for name in ('config', 'config.toml')), 'ancestor configuration')
            home = base / 'home'; home.mkdir(); cargo_home = base / 'cargo'; cargo_home.mkdir()
            with MetadataGateway(deadline=deadline) as gateway:
                config = ('[source.crates-io]\nreplace-with="review"\n[source.review]\n'
                    f'registry="sparse+{gateway.origin}/index/"\n[http]\nproxy="{gateway.origin}"\n'
                    'timeout=30\n[net]\nretry=0\n').encode()
                stub = b'// First-party metadata stub; never compile SDK code.\n'
                marker = b'fn main() { std::fs::write("EXECUTED", "unexpected").unwrap(); }\n'
                inputs = (dict(WORKSPACE_MANIFESTS, **{'apps/api/src/lib.rs': stub,
                    'crates/domain/src/lib.rs': stub, 'apps/api/build.rs': marker}) if workspace else
                    {'Cargo.toml': MANIFEST, 'src/lib.rs': stub, 'build.rs': marker})
                inputs['.cargo/config.toml'] = config
                for name, body in inputs.items():
                    path = work / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(body)
                env = {'PATH': str(tools['cargo'].parent) + os.pathsep + os.defpath,
                    'HOME': str(home), 'CARGO_HOME': str(cargo_home), 'RUSTC': str(tools['rustc']),
                    'CARGO_TARGET_DIR': str(base / 'target'), 'TMPDIR': temp, 'LANG': 'C.UTF-8',
                    'NO_PROXY': '', 'no_proxy': ''}
                env.update({key: gateway.origin for key in ('CARGO_HTTP_PROXY', 'HTTP_PROXY',
                    'HTTPS_PROXY', 'ALL_PROXY', 'http_proxy', 'https_proxy', 'all_proxy')})
                stage = 'generate-lockfile'
                _require(all(_fingerprint(path) == hashes[name] for name, path in tools.items()), 'changed tools')
                try:
                    run_captured([str(tools['cargo']), 'generate-lockfile', '--manifest-path', str(work / 'Cargo.toml')],
                        cwd=work, env=env, timeout=_remaining(deadline), max_output_bytes=65536)
                finally:
                    gateway.check()
                lock = _read_lock(work / 'Cargo.lock'); graph = parse_lock(lock, workspace=workspace)
                _require(all((work / name).read_bytes() == body for name, body in inputs.items()), 'changed inputs')
                _require({p.relative_to(work).as_posix() for p in work.rglob('*') if not p.is_dir()}
                    == set(inputs) | {'Cargo.lock'} and not any(p.is_symlink() for p in work.rglob('*')),
                    'unexpected project output')
                _require(not (base / 'target').exists() and not any(cargo_home.rglob('*.crate'))
                    and not any((cargo_home / 'registry' / n).exists() for n in ('cache', 'src')), 'artifact/build output')
                stats = gateway.check()
                progress_http = {key: stats[key] for key in
                    ('requests', 'artifact_requests', 'index_packages', 'index_bytes', 'served_bytes')}
                progress_http['pruned_index_versions_count'] = len(stats['pruned_index_versions'])
                progress = {'profile': ('observed-worker-workspace-lock-only-not-corroboration' if workspace
                    else 'observed-sdk-lock-only-not-corroboration'),
                    'registry_records': len(graph) - len(local_names), 'tools': hashes,
                    'selection_qualification': {key: qualification[key] for key in
                        ('profile', 'leaf_version', 'excluded_versions', 'lock_sha256')},
                    'manifest_sha256': hashlib.sha256(manifest).hexdigest(),
                    'lock_sha256': hashlib.sha256(lock).hexdigest(),
                    'http': progress_http, 'build_marker_absent': True}
                if workspace:
                    progress.update(manifest_hashes=manifest_hashes,
                        candidate_scope='private-fixed-workspace-metadata-only',
                        workspace_members=['apps/api', 'crates/domain'])
                progress_line = json.dumps(progress, sort_keys=True)
                emitted_bytes = len(progress_line.encode()) + 1
                _require(emitted_bytes <= MAX_REPORT, 'progress report budget')
                print(progress_line, flush=True)
                candidates = []; report_bytes = 0; last_checked = gateway.selection_time
                for record in graph:
                    name, version = record['package'], record['version']
                    if name in local_names:
                        continue
                    stage = 'candidate metadata ' + name + '@' + version
                    _remaining(deadline); _require(name in gateway.indexes, 'missing observed index')
                    endpoint = metadata_endpoint('cargo', name, version)
                    api = read_document(endpoint); _remaining(deadline)
                    deps = read_document(endpoint + '/dependencies'); _remaining(deadline)
                    checked = validate_check_clock(datetime.now(timezone.utc))
                    _require(checked >= last_checked, 'clock'); last_checked = checked
                    candidate = correlate_candidate(name, version, gateway.indexes[name], read_json(api),
                        read_json(deps), checked)
                    _require(candidate['checksum'] == record['checksum'], 'lock/API checksum drift')
                    declared = {d['package'] for d in candidate['dependencies']}
                    _require(all(d['package'] in declared for d in record['dependencies']), 'undeclared lock edge')
                    candidate['sources'] = [{'endpoint': url, 'sha256': hashlib.sha256(body).hexdigest()}
                        for url, body in ((index_endpoint(name), gateway.indexes[name]),
                                          (endpoint, api), (endpoint + '/dependencies', deps))]
                    report_bytes += len(json.dumps(candidate).encode())
                    _require(report_bytes <= MAX_REPORT, 'report budget'); candidates.append(candidate)
                finished = validate_check_clock(datetime.now(timezone.utc)); _require(finished >= last_checked >= started, 'clock')
                _require(all(_fingerprint(path) == hashes[name] for name, path in tools.items()), 'changed tools')
                report = {'profile': ('observed-worker-workspace-lock-and-metadata-not-install-approval' if workspace
                    else 'observed-sdk-lock-and-metadata-not-install-approval'),
                    'started_at': started.isoformat(), 'checked_at': finished.isoformat(), 'tools': hashes,
                    'versions': qualification['versions'], 'manifest_sha256': hashlib.sha256(manifest).hexdigest(),
                    'selection_qualification': qualification['profile'],
                    'lock_sha256': hashlib.sha256(lock).hexdigest(), 'lockfile': lock.decode(),
                    'graph': graph, 'candidates': candidates, 'http': gateway.check(), 'build_marker_absent': True}
                if workspace:
                    report.update(manifest_hashes=manifest_hashes,
                        candidate_scope='private-fixed-workspace-metadata-only',
                        workspace_members=['apps/api', 'crates/domain'])
                _require(len(json.dumps(report).encode()) + 1 + emitted_bytes <= MAX_REPORT, 'report budget')
                return report
    except GraphRejected:
        raise
    except (OSError, ValueError, KeyError, TypeError, RecursionError, FixtureRejected,
            SparseRejected, NativeProcessRejected):
        raise GraphRejected('SDK metadata observation blocked: ' + stage) from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cargo', required=True, type=Path)
    parser.add_argument('--rustc', required=True, type=Path)
    parser.add_argument('--workspace', action='store_true', help='Observe the fixed private API/core workspace only')
    args = parser.parse_args()
    try:
        report = observe(args.cargo, args.rustc, workspace=args.workspace)
    except GraphRejected as error:
        print('BLOCKED: ' + str(error)); return 1
    print(json.dumps(report, sort_keys=True)); return 0


if __name__ == '__main__':
    raise SystemExit(main())
