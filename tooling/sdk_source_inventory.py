"""Fixed read-only Worker SDK source inventory; never installation/build approval."""
import argparse
from contextlib import redirect_stdout
from datetime import datetime, timezone
import hashlib
from http.client import HTTPException
import json
from pathlib import Path
import re
import tarfile
import time
import tomllib
import zlib
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, build_opener

import cargo_candidate_graph as graph
from cargo_sparse_metadata import index_endpoint
from dependency_advisories import fetch_advisories, KINDS
from dependency_install import _unpack
from dependency_metadata import validate_check_clock, validate_publication_time
from dependency_registry import RejectRedirect, metadata_endpoint
from private_rust_wasm import _core_inputs
from rust_toolchain_observation import _physical, _fingerprint, HEADERS
from security_review import SECRET_RULES

EXPECTED_LOCK = 'db5c538d6e51ba3b30e115d834ed1ce6e4809e3e76af22f9d729ab74c7ce8321'
EXPECTED_MANIFESTS = {
    'Cargo.toml': 'f1e998d1522a97837f545cbf3161da1acd063b2cdbf615eb5d578bbf52d36c4e',
    'apps/api/Cargo.toml': 'f674ac4a7d062eb43088ebfc2f71a1f032cace5c81f2049e65574890993f1605',
    'crates/domain/Cargo.toml': 'ed166c8f7366920550e1ba32af0ece99395e809571edbab0ef0a90949fb5c284',
}
PROFILE = 'read-only-sdk-source-inventory-not-install-or-build-approval'
GRAPH_PROFILE = 'observed-worker-workspace-lock-and-metadata-not-install-approval'
COUNT = 81
MAX_ARTIFACT = 16 * 1024 * 1024
MAX_COMPRESSED = 128 * 1024 * 1024
MAX_EXPANDED = 512 * 1024 * 1024
MAX_FILES = 20000
MAX_REPORT = 8 * 1024 * 1024
MAX_MANIFEST = 2 * 1024 * 1024
SECONDS = 600
TIMEOUT = 15
ROOT = Path(__file__).resolve().parents[1]
_SHA = re.compile(r'[0-9a-f]{64}\Z')
_NAME = re.compile(r'[A-Za-z0-9_-]{1,128}\Z')


class InventoryRejected(ValueError):
    """Fixed structural stage labels only; never provider/native/source text."""


def _require(value, stage):
    if not value:
        raise InventoryRejected('SDK source inventory blocked: ' + stage)


def _hash(body):
    return hashlib.sha256(body).hexdigest()


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()


def _now():
    return validate_check_clock(datetime.now(timezone.utc))


def _instant(value):
    _require(type(value) is str and value.endswith(('+00:00', 'Z')), 'UTC timestamp')
    return validate_check_clock(datetime.fromisoformat(value.replace('Z', '+00:00')))


def _checkpoint(previous, deadline):
    checked = _now()
    _require(checked >= previous and time.monotonic() < deadline, 'clock/deadline')
    return checked


class _Discard:
    """Suppress metadata progress without retaining unbounded report text."""
    def __init__(self):
        self.size = 0

    def write(self, value):
        self.size += len(value.encode())
        _require(self.size <= MAX_REPORT, 'metadata output bound')
        return len(value)

    def flush(self):
        pass


def _bindings(cargo, rustc):
    tools = graph._tools(cargo, rustc)
    for path in tools.values():
        _physical(path)
    hashes = {name: _fingerprint(path) for name, path in tools.items()}
    _require(hashes == graph.TOOL_HASHES, 'provided tool bindings')
    manifests = {name: _hash(body) for name, body in graph.WORKSPACE_MANIFESTS.items()}
    _require(manifests == EXPECTED_MANIFESTS, 'fixed manifest bindings')
    core = {name: _hash(body) for name, body in _core_inputs().items()}
    # Bind the local implementation bytes too; this is drift detection, not a
    # claim of an atomic execution snapshot or approval of changed gate code.
    implementations = {}
    for name in ('sdk_source_inventory.py', 'cargo_candidate_graph.py', 'cargo_sparse_metadata.py',
                 'cargo_metadata_fixture.py', 'dependency_advisories.py', 'dependency_install.py',
                 'dependency_metadata.py', 'dependency_registry.py', 'dependency_json.py',
                 'private_rust_wasm.py', 'rust_toolchain_observation.py', 'security_review.py'):
        path = ROOT / 'tooling' / name
        _require(not any(p.is_symlink() for p in (path, *path.parents))
                 and path.is_file() and path.stat().st_size <= MAX_MANIFEST, 'implementation input')
        with path.open('rb') as stream:
            body = stream.read(MAX_MANIFEST + 1)
        _require(len(body) <= MAX_MANIFEST, 'implementation input')
        implementations[name] = _hash(body)
    return {'tools': hashes, 'manifest_hashes': manifests, 'core': core,
            'implementations': implementations}


def _declarations(candidate, record):
    dependencies = candidate.get('dependencies')
    _require(type(dependencies) is list and len(dependencies) <= 256, 'candidate declarations')
    seen = set(); declared = set()
    keys = {'alias', 'package', 'requirement', 'kind', 'optional', 'default_features',
            'features', 'target', 'alias_api_confirmed'}
    for dep in dependencies:
        _require(type(dep) is dict and dep.keys() == keys, 'candidate declarations')
        _require(all(type(dep[k]) is str and _NAME.fullmatch(dep[k]) for k in ('alias', 'package'))
                 and type(dep['requirement']) is str and 0 < len(dep['requirement']) <= 1024
                 and dep['kind'] in ('normal', 'build', 'dev')
                 and all(type(dep[k]) is bool for k in ('optional', 'default_features', 'alias_api_confirmed'))
                 and type(dep['features']) is list and len(dep['features']) <= 2048
                 and all(type(f) is str and 0 < len(f) <= 1024 for f in dep['features'])
                 and (dep['target'] is None or type(dep['target']) is str and 0 < len(dep['target']) <= 1024),
                 'candidate declarations')
        identity = (dep['alias'], dep['kind'], dep['target'])
        _require(identity not in seen, 'duplicate candidate declaration')
        seen.add(identity); declared.add(dep['package'])
    _require(all(edge['package'] in declared for edge in record['dependencies']), 'undeclared graph edge')
    features = candidate.get('features')
    _require(type(features) is dict and len(features) <= 2048
             and all(type(k) is str and 0 < len(k) <= 1024 and type(v) is list and len(v) <= 2048
                     and all(type(s) is str and 0 < len(s) <= 1024 for s in v)
                     for k, v in features.items()), 'candidate features')


def _metadata(report, started, checked):
    """Validate only the fresh internal observation, never an accepted saved input."""
    _require(type(report) is dict and len(_json(report)) <= MAX_REPORT, 'metadata report')
    _require(report.get('profile') == GRAPH_PROFILE
             and report.get('candidate_scope') == 'private-fixed-workspace-metadata-only'
             and report.get('workspace_members') == ['apps/api', 'crates/domain']
             and report.get('selection_qualification') == 'synthetic-cargo-generate-lockfile-age-filtered-only'
             and report.get('tools') == graph.TOOL_HASHES
             and report.get('build_marker_absent') is True
             and report.get('versions') == HEADERS, 'metadata profile')
    http = report.get('http')
    _require(type(http) is dict and http.keys() == {'artifact_requests', 'requests', 'index_packages',
        'index_bytes', 'served_bytes', 'pruned_index_versions'}
        and type(http.get('artifact_requests')) is int and http['artifact_requests'] == 0
        and all(type(http.get(k)) is int and 0 <= http[k] <= bound for k, bound in (
            ('requests', graph.MAX_REQUESTS), ('index_packages', graph.MAX_PACKAGES),
            ('index_bytes', graph.MAX_INDEX_TOTAL), ('served_bytes', graph.MAX_SERVED)))
        and type(http.get('pruned_index_versions')) is list, 'metadata-only HTTP bindings')
    _require(started <= _instant(report['started_at']) <= _instant(report['checked_at']) <= checked,
             'metadata invocation time')
    lock = report.get('lockfile')
    _require(type(lock) is str and len(lock) <= graph.MAX_LOCK, 'lock bytes')
    lock = lock.encode()
    _require(_hash(lock) == EXPECTED_LOCK == report.get('lock_sha256')
             and report.get('manifest_hashes') == EXPECTED_MANIFESTS
             and report.get('manifest_sha256') == EXPECTED_MANIFESTS['Cargo.toml'], 'manifest/lock bindings')
    selected = graph.parse_lock(lock, workspace=True)
    _require(report.get('graph') == selected and len(selected) == COUNT + 2, 'selected graph')
    local = [r for r in selected if r['checksum'] is None]
    registry = [r for r in selected if r['checksum'] is not None]
    _require({(r['package'], r['version']) for r in local} == {
        ('dungeon-mastery-api', '0.0.0'), ('dungeon-mastery-domain', '0.0.0')}
        and len(local) == 2 and len(registry) == COUNT, 'selected inventory')
    _require(http['index_packages'] >= len({r['package'] for r in registry}), 'complete index inventory')
    candidates = report.get('candidates')
    _require(type(candidates) is list and len(candidates) == COUNT, 'candidate inventory')
    by_id = {}
    for candidate in candidates:
        _require(type(candidate) is dict, 'candidate record')
        identity = (candidate.get('package'), candidate.get('version'))
        _require(identity not in by_id, 'candidate identity')
        by_id[identity] = candidate
    _require(set(by_id) == {(r['package'], r['version']) for r in registry}, 'candidate identity')
    for record in registry:
        name, version = record['package'], record['version']
        candidate = by_id[(name, version)]
        _require(candidate.get('profile') == 'read-only-cargo-index-api-candidate-not-install-approval'
                 and candidate.get('checksum') == record['checksum']
                 and type(candidate.get('version_id')) is int and candidate['version_id'] > 0,
                 'candidate checksum/profile')
        observed = _instant(candidate['checked_at'])
        _require(_instant(report['started_at']) <= observed <= _instant(report['checked_at']),
                 'candidate invocation time')
        validate_publication_time(candidate.get('published_at'), observed)
        validate_publication_time(candidate.get('published_at'), checked)
        endpoint = metadata_endpoint('cargo', name, version)
        sources = candidate.get('sources')
        expected = [index_endpoint(name), endpoint, endpoint + '/dependencies']
        _require(type(sources) is list and len(sources) == 3
                 and all(type(s) is dict and s.keys() == {'endpoint', 'sha256'}
                         and s.get('endpoint') == url and type(s.get('sha256')) is str
                         and _SHA.fullmatch(s['sha256']) for s, url in zip(sources, expected))
                 and sources[0]['sha256'] == candidate.get('index_sha256'), 'candidate source bindings')
        _declarations(candidate, record)
    return registry, by_id


def _advisory(result, name, version, started, checked):
    endpoints = ['https://api.github.com/advisories?' + urlencode({
        'ecosystem': 'rust', 'affects': name + '@' + version,
        'is_withdrawn': 'false', 'type': kind, 'per_page': '100'}) for kind in KINDS]
    _require(type(result) is dict and result.keys() == {
        'ecosystem', 'package', 'version', 'endpoints', 'checked_at', 'findings'}
        and result.get('ecosystem') == 'cargo' and result.get('package') == name
        and result.get('version') == version and result.get('endpoints') == endpoints
        and result.get('findings') == [], 'complete clean advisory bindings')
    _require(started <= _instant(result['checked_at']) <= checked, 'advisory invocation time')


def _endpoint(name, version):
    metadata_endpoint('cargo', name, version)
    return f'https://static.crates.io/crates/{name}/{name}-{version}.crate'


def _download(name, version):
    """Fixed public endpoint; one attempt, no auth or fallback, no redirects."""
    try:
        endpoint = _endpoint(name, version)
        request = Request(endpoint, headers={'Accept-Encoding': 'identity',
            'User-Agent': 'Dungeon-Mastery-SDK-source-inventory'}, method='GET')
        with build_opener(RejectRedirect()).open(request, timeout=TIMEOUT) as response:
            _require(response.status == 200 and response.geturl() == endpoint, 'artifact endpoint/status')
            h = response.headers
            _require(h.get_all('Link') is None and h.get_all('Transfer-Encoding') is None,
                     'artifact pagination/transfer')
            _require(len({key.lower() for key in h.keys()}) == len(h.keys()), 'artifact duplicate header')
            _require(h.get('Content-Encoding', 'identity').strip().lower() == 'identity'
                     and h.get('Content-Range') is None and h.get('Location') is None,
                     'artifact encoding/range')
            length = h.get('Content-Length')
            _require(length is None or (re.fullmatch(r'[0-9]+', length) and int(length) <= MAX_ARTIFACT),
                     'artifact length')
            body = response.read(MAX_ARTIFACT + 1)
            _require(type(body) is bytes and 0 < len(body) <= MAX_ARTIFACT
                     and (length is None or len(body) == int(length)), 'artifact byte bounds')
        return body
    except InventoryRejected:
        raise
    except (OSError, URLError, HTTPException, ValueError, TypeError, OverflowError):
        raise InventoryRejected('SDK source inventory blocked: artifact transport') from None


def _path(value):
    _require(type(value) is str and 0 < len(value) <= 512
             and all(32 <= ord(c) <= 126 for c in value) and '\\' not in value
             and all(p not in ('', '.', '..') for p in value.split('/'))
             and not any(pattern.search(value.encode()) for _, pattern in SECRET_RULES), 'source path')
    return value


def _catalogue(files, name, version):
    """Pure archive DATA catalogue; filename hints never establish execution roles."""
    _require(type(files) is dict and 0 < len(files) <= MAX_FILES, 'source inventory')
    records = []
    for path, body in sorted(files.items()):
        _path(path)
        _require(type(body) is bytes, 'source bytes')
        records.append({'path': path, 'bytes': len(body), 'sha256': _hash(body)})
    manifest = files.get('Cargo.toml')
    _require(type(manifest) is bytes and len(manifest) <= MAX_MANIFEST, 'normalized manifest')
    doc = tomllib.loads(manifest.decode('utf-8'))
    package = doc.get('package')
    _require(type(package) is dict and package.get('name') == name and package.get('version') == version
             and not any(k in doc for k in ('workspace', 'patch', 'replace')), 'archive package identity/source')
    build = package.get('build')
    _require(build is None or type(build) is bool or type(build) is str, 'build declaration')
    build_path = (_path(build) if type(build) is str else 'build.rs')
    enabled = build is not False and (build is not None or build_path in files)
    _require(not enabled or build_path in files, 'missing declared build file')
    lib = doc.get('lib', {})
    _require(type(lib) is dict and not ('proc-macro' in lib and 'proc_macro' in lib),
             'ambiguous library declaration')
    proc_macro = lib.get('proc-macro', lib.get('proc_macro', False))
    _require(type(proc_macro) is bool, 'library declaration')
    if 'path' in lib:
        _require(_path(lib['path']) in files, 'missing declared library file')
    bins = doc.get('bin', [])
    _require(type(bins) is list and len(bins) <= 256, 'binary declarations')
    explicit = []
    for binary in bins:
        _require(type(binary) is dict and type(binary.get('name')) is str
                 and _NAME.fullmatch(binary['name']), 'binary declaration')
        _path(binary['name'])
        item = {'name': binary['name'], 'declaration_sha256': _hash(_json(binary))}
        if 'path' in binary:
            item['path'] = _path(binary['path'])
            _require(item['path'] in files, 'missing declared binary file')
        explicit.append(item)
    _require(type(package.get('autobins', True)) is bool, 'automatic binary declaration')
    automatic = [p for p in files if p == 'src/main.rs' or re.fullmatch(r'src/bin/[^/]+\.rs', p)
                 or re.fullmatch(r'src/bin/[^/]+/main\.rs', p)]
    declarations = []
    def dependencies(table, target=None):
        _require(type(table) is dict, 'dependency table')
        for field in ('dependencies', 'dev-dependencies', 'build-dependencies'):
            rows = table.get(field, {})
            _require(type(rows) is dict and len(rows) <= 256, 'dependency declarations')
            for alias, value in sorted(rows.items()):
                _require(type(alias) is str and _NAME.fullmatch(alias)
                         and (type(value) is str or type(value) is dict), 'dependency declaration')
                _path(alias)
                if type(value) is dict:
                    _require(not any(k in value for k in ('path', 'git', 'branch', 'tag', 'rev', 'registry', 'registry-index', 'workspace')),
                             'archive dependency source override')
                declarations.append({'alias': alias, 'kind': field,
                    'target_sha256': None if target is None else _hash(target.encode()),
                    'declaration_sha256': _hash(_json(value))})
                _require(len(declarations) <= 256, 'dependency declaration count')
    dependencies(doc)
    targets = doc.get('target', {})
    _require(type(targets) is dict and len(targets) <= 256, 'target declarations')
    for target, table in sorted(targets.items()):
        _require(type(target) is str and len(target) <= 1024, 'target declaration')
        dependencies(table, target)
    features = doc.get('features', {})
    _require(type(features) is dict, 'feature declarations')
    links = package.get('links')
    _require(links is None or type(links) is str and 0 < len(links) <= 1024, 'native links declaration')
    return {'package': name, 'version': version, 'files': records, 'file_count': len(records),
        'file_bytes': sum(r['bytes'] for r in records), 'files_sha256': _hash(_json(records)),
        'normalized_manifest_sha256': _hash(manifest),
        'original_manifest_sha256': _hash(files['Cargo.toml.orig']) if 'Cargo.toml.orig' in files else None,
        'vcs_info_sha256': _hash(files['.cargo_vcs_info.json']) if '.cargo_vcs_info.json' in files else None,
        'declarations': declarations, 'features_sha256': _hash(_json(features)), 'feature_count': len(features),
        'capabilities': {'build': {'specified': 'build' in package, 'enabled': enabled,
                                  'path': build_path, 'file_present': build_path in files},
            'links_sha256': None if links is None else _hash(links.encode()),
            'proc_macro': proc_macro, 'explicit_bins': explicit,
            'autobins': package.get('autobins', True), 'automatic_bin_files': sorted(automatic),
            'filename_hints': sorted(p for p in files if re.search(
                r'(?i)(?:build\.rs$|bindgen|codegen|generat|\.(?:proto|wit)$)', p))},
        'assessment': 'structural-declarations-and-filename-hints-only-source-role-review-required'}


def observe_sources(cargo, rustc):
    """Fresh fixed complete metadata/advisories before any in-memory source read."""
    stage = 'provided bindings'
    try:
        deadline = time.monotonic() + SECONDS
        started = checked = _now()
        bindings = _bindings(cargo, rustc)
        checked = _checkpoint(checked, deadline)
        stage = 'fresh metadata'
        with redirect_stdout(_Discard()):
            report = graph.observe(cargo, rustc, workspace=True)
        checked = _checkpoint(checked, deadline)
        _require(_bindings(cargo, rustc) == bindings, 'changed metadata-phase bindings')
        registry, candidates = _metadata(report, started, checked)
        frozen = _hash(_json(report))
        stage = 'complete advisories'
        advisories = []
        for record in registry:
            checked = _checkpoint(checked, deadline)
            lookup_started = checked
            advisory = fetch_advisories('cargo', record['package'], record['version'])
            checked = _checkpoint(checked, deadline)
            _advisory(advisory, record['package'], record['version'], lookup_started, checked)
            advisories.append(advisory)
        _require(len(advisories) == COUNT, 'complete advisory inventory')
        _require(_bindings(cargo, rustc) == bindings and _hash(_json(report)) == frozen, 'changed pre-artifact bindings')
        checked = _checkpoint(checked, deadline)
        _metadata(report, started, checked)
        stage = 'source inventory'
        packages = []; compressed = expanded = file_count = 0
        for record in registry:
            checked = _checkpoint(checked, deadline)
            name, version = record['package'], record['version']
            body = _download(name, version)
            checked = _checkpoint(checked, deadline)
            compressed += len(body)
            _require(type(body) is bytes and 0 < len(body) <= MAX_ARTIFACT
                     and compressed <= MAX_COMPRESSED, 'compressed source budget')
            _require(_hash(body) == record['checksum'], 'source checksum')
            files = _unpack(body, name + '-' + version)
            checked = _checkpoint(checked, deadline)
            file_count += len(files); expanded += sum(len(b) for b in files.values())
            _require(file_count <= MAX_FILES and expanded <= MAX_EXPANDED, 'expanded source budget')
            catalogue = _catalogue(files, name, version)
            catalogue.update(endpoint=_endpoint(name, version), checksum=record['checksum'],
                compressed_bytes=len(body), checked_at=checked.isoformat(),
                metadata={'published_at': candidates[(name, version)]['published_at'],
                          'checked_at': candidates[(name, version)]['checked_at'],
                          'sources': candidates[(name, version)]['sources']})
            packages.append(catalogue)
            _require(len(_json(packages)) <= MAX_REPORT, 'source report budget')
            del files, body
        stage = 'final bindings'
        checked = _checkpoint(checked, deadline)
        _require(_bindings(cargo, rustc) == bindings and _hash(_json(report)) == frozen, 'changed final bindings')
        _metadata(report, started, checked)
        for record, advisory in zip(registry, advisories):
            _advisory(advisory, record['package'], record['version'], started, checked)
        checked = _checkpoint(checked, deadline)
        result = {'profile': PROFILE, 'started_at': started.isoformat(), 'checked_at': checked.isoformat(),
            'bindings': bindings, 'lock_sha256': EXPECTED_LOCK, 'registry_records': COUNT, 'local_records': 2,
            'metadata_sha256': frozen, 'advisories': advisories, 'packages': packages,
            'compressed_bytes': compressed, 'file_bytes': expanded, 'file_count': file_count,
            'limits': {'compressed_archive': MAX_ARTIFACT, 'compressed_total': MAX_COMPRESSED,
                'expanded_total_file_bytes': MAX_EXPANDED, 'total_files': MAX_FILES,
                'expanded_tar_per_archive': 64 * 1024 * 1024, 'members_per_archive': 5000,
                'report_bytes': MAX_REPORT, 'socket_seconds': TIMEOUT, 'monotonic_seconds': SECONDS},
            'limitations': ['read-only-not-approval', 'source-role-review-required',
                'fresh-gates-required-before-future-source-review-or-build',
                'no-hard-sandbox-time-interrupt-atomic-snapshot-or-kernel-quota']}
        _require(len(packages) == COUNT and len(_json(result)) <= MAX_REPORT, 'complete report budget')
        _checkpoint(checked, deadline)
        return result
    except InventoryRejected:
        raise
    except (OSError, ValueError, TypeError, KeyError, RecursionError, OverflowError, HTTPException,
            EOFError, tarfile.TarError, zlib.error):
        raise InventoryRejected('SDK source inventory blocked: ' + stage) from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cargo', required=True, type=Path)
    parser.add_argument('--rustc', required=True, type=Path)
    args = parser.parse_args()
    try:
        result = observe_sources(args.cargo, args.rustc)
    except InventoryRejected as error:
        print('BLOCKED: ' + str(error)); return 1
    print(_json(result).decode()); return 0


if __name__ == '__main__':
    raise SystemExit(main())
