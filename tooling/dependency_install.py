"""Frozen, script-free dependency materialization. CLI has no offline-proof bypass."""
import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import gzip
import hashlib
from http.client import HTTPException
import io
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib
from urllib.error import URLError
from urllib.request import Request, build_opener

from dependency_npm_peers import read_npm_peers
from dependency_json import loads as read_json
from dependency_artifacts import MAX_ARTIFACT_BYTES, match_artifact_bytes
from native_process import NativeProcessRejected, run_captured
from dependency_binding import inspect_npm_registry_graph, inspect_cargo_registry_graph
from dependency_graph import read_npm_requirements, read_cargo_exact_pins
from dependency_locks import MAX_INPUT_BYTES, require_matching_inputs
from dependency_registry import (RejectRedirect, fetch_npm_declared_package,
                                 fetch_cargo_declared_package, npm_execution_bindings)
import vue_hook_disposition as hook_policy

MAX_TOTAL_BYTES = 64 * 1024 * 1024
MAX_FILES = 5000
MAX_PACKAGES = 128
SCOPED_NPM_ROOT = Path(__file__).resolve().parent / 'vue-typecheck'


class InstallRejected(ValueError):
    """No installer result may be published for this input."""


def _require(condition, message):
    if not condition:
        raise InstallRejected(message)


def _read(path, limit):
    _require(path.is_file() and not path.is_symlink(), 'Required regular input missing')
    with path.open('rb') as stream:
        body = stream.read(limit + 1)
    _require(len(body) <= limit, 'Input exceeds size limit')
    return body


def fetch_package(ecosystem, name, version, *, npm_runtime_caret=False, npm_runtime_peers=False, npm_execution_bindings=False):
    """Fresh canonical metadata only. Tests replace this function, never CLI flags."""
    _require(type(npm_runtime_caret) is bool and type(npm_runtime_peers) is bool
             and type(npm_execution_bindings) is bool
             and (not npm_execution_bindings or ecosystem == 'npm')
             and (not npm_runtime_peers or npm_runtime_caret)
             and (not (npm_runtime_caret or npm_runtime_peers) or ecosystem == 'npm'),
             'Unsupported dependency requirement profile')
    if ecosystem == 'npm' and (npm_runtime_caret or npm_execution_bindings):
        return fetch_npm_declared_package(name, version, runtime_caret=npm_runtime_caret,
            runtime_peers=npm_runtime_peers, include_execution_bindings=npm_execution_bindings)
    fetch = fetch_npm_declared_package if ecosystem == 'npm' else fetch_cargo_declared_package
    return fetch(name, version)


def download_artifact(url):
    """Only called after complete metadata checks; never follow redirects."""
    request = Request(url, headers={'Accept-Encoding': 'identity',
                                   'User-Agent': 'Dungeon-Mastery-dependency-gate'})
    with build_opener(RejectRedirect()).open(request, timeout=15) as response:
        _require(response.status == 200 and response.geturl() == url, 'Artifact endpoint/status mismatch')
        headers = response.headers
        _require(headers.get('Content-Encoding', 'identity').strip().lower() == 'identity',
                 'Encoded artifact transport unsupported')
        length = headers.get('Content-Length')
        _require(length is None or (re.fullmatch(r'[0-9]+', length) and int(length) <= MAX_ARTIFACT_BYTES),
                 'Artifact length rejected')
        body = response.read(MAX_ARTIFACT_BYTES + 1)
        _require(len(body) <= MAX_ARTIFACT_BYTES and (length is None or len(body) == int(length)),
                 'Artifact length mismatch')
        return body


def _unpack(body, prefix):
    """Inspect bounded regular archive members in memory; no extractall or code."""
    files, seen, size = {}, set(), 0
    # Cap the entire expanded tar stream, including PAX/GNU headers, before parsing.
    with gzip.GzipFile(fileobj=io.BytesIO(body)) as compressed:
        expanded = compressed.read(MAX_TOTAL_BYTES + 1)
    _require(len(expanded) <= MAX_TOTAL_BYTES, 'Expanded tar stream exceeds limit')
    with tarfile.open(fileobj=io.BytesIO(expanded), mode='r:') as archive:
        for member in archive:
            name = member.name.rstrip('/') if member.isdir() else member.name
            parts = name.split('/')
            _require(parts[0] == prefix and all(p not in ('', '.', '..') for p in parts)
                     and '\\' not in name and not name.startswith('/') and name not in seen,
                     'Noncanonical or duplicate archive path')
            seen.add(name)
            _require(len(seen) <= MAX_FILES and not member.issparse()
                     and (member.isfile() or member.isdir()), 'Unsupported archive member')
            relative = '/'.join(parts[1:])
            _require(not any(p in ('.cargo', '.git', '.cargo-checksum.json', 'node_modules') for p in parts[1:]),
                     'Archive configuration/checksum override rejected')
            if member.isdir():
                continue
            _require(relative, 'Archive file lacks package prefix')
            size += member.size
            _require(0 <= member.size and size <= MAX_TOTAL_BYTES, 'Expanded archive exceeds limit')
            content = archive.extractfile(member).read(member.size + 1)
            _require(len(content) == member.size, 'Truncated archive file')
            files[relative] = content
    file_paths = {prefix + '/' + p for p in files}
    # Reject a file as an ancestor of another file/directory before any writes.
    for name in seen:
        _require(not any('/'.join(name.split('/')[:i]) in
                         file_paths for i in range(1, len(name.split('/')))),
                 'Archive file/directory collision')
    return files


def _archive_manifest(ecosystem, entry, files, pins, peers=(), *, npm_runtime_caret=False, npm_runtime_peers=False, execution=None, artifact=None):
    if ecosystem == 'npm':
        manifest = read_json(files['package.json'])
        if execution is not None:
            archive_bindings = npm_execution_bindings(manifest, artifact)
            _require(archive_bindings == {key: execution.get(key) for key in archive_bindings}
                     and not any(Path(name).name == 'binding.gyp' for name in files),
                     'Archive execution declarations differ from reviewed metadata')
        actual = set(read_npm_requirements(manifest, include_dev=False, runtime_caret=npm_runtime_caret, runtime_peers=npm_runtime_peers).items())
        _require((read_npm_peers(manifest) if npm_runtime_peers else ()) == peers,
                 'Archive peer declarations differ from checked graph')
        _require(not any(k in manifest for k in ('os', 'cpu', 'libc')),
                 'Platform-dependent npm archive unsupported')
        name, version = manifest.get('name'), manifest.get('version')
    else:
        manifest = tomllib.loads(files['Cargo.toml'].decode())
        actual = read_cargo_exact_pins(manifest)
        _require(not any(k in manifest for k in ('workspace', 'patch', 'replace')),
                 'Cargo archive source override unsupported')
        name, version = manifest['package']['name'], manifest['package']['version']
    _require((name, version) == (entry.package, entry.version) and actual == pins,
             'Archive identity/dependencies differ from checked graph')


def _tool(name):
    located = shutil.which(name)
    _require(located, 'Required preinstalled tool unavailable: ' + name)
    path = Path(located).resolve()
    _require(path.name != 'rustup', 'Use preinstalled physical Cargo/rustc, not rustup shims')
    return str(path)


def _run(command, cwd, env):
    try:
        return run_captured(command, cwd=cwd, env=env)
    except NativeProcessRejected as error:
        message = {'exit': 'Native dependency command failed',
                   'output': 'Native output exceeds limit',
                   'unavailable': 'Dependency evidence or native materialization rejected'}[error.reason]
        raise InstallRejected(message) from None


def _materialize(ecosystem, stage, packages, manifest, lock, *, npm_command=None, boundary=None):
    _require(boundary is None or callable(boundary), 'Native boundary guard required')
    def run(command, work, env):
        if boundary is not None: boundary()
        value = _run(command, work, env)
        if boundary is not None: boundary()
        return value
    work, home = stage / 'workspace', stage / 'home'
    work.mkdir(); home.mkdir()
    env = {'PATH': os.environ.get('PATH', os.defpath), 'HOME': str(home),
           'LANG': 'C.UTF-8', 'TMPDIR': str(stage)}
    if ecosystem == 'npm':
        tool = _tool('npm')
        if npm_command is not None:
            _require(isinstance(npm_command, tuple) and len(npm_command) == 2
                     and all(isinstance(value, str) and Path(value).is_absolute()
                             and Path(value).is_file() for value in npm_command)
                     and npm_command == (_tool('node'), tool), 'Unrecognized physical npm command')
        npm_prefix = npm_command if npm_command is not None else (tool,)
        (work / 'package.json').write_bytes(manifest)
        (work / 'package-lock.json').write_bytes(lock)
        user, global_config = home / 'user.npmrc', home / 'global.npmrc'
        user.touch(); global_config.touch()
        flags = ['--offline', '--include=dev', '--ignore-scripts', '--no-audit', '--no-fund', '--bin-links=false',
                 '--cache=' + str(stage / 'cache'), '--userconfig=' + str(user),
                 '--globalconfig=' + str(global_config), '--update-notifier=false']
        commands = []
        for index, (_, body, _, _) in enumerate(packages):
            path = stage / f'artifact-{index}.tgz'; path.write_bytes(body)
            commands.append([*npm_prefix, 'cache', 'add', str(path), *flags])
        commands.append([*npm_prefix, 'ci', *flags])
    else:
        tool, rustc = _tool('cargo'), _tool('rustc')
        # CARGO_HOME does not suppress config discovery along the cwd ancestry.
        for ancestor in (work, *work.parents):
            _require(not any((ancestor / '.cargo' / n).exists() for n in ('config', 'config.toml')),
                     'Ancestor Cargo configuration rejected')
        env.update(CARGO_HOME=str(home / 'cargo'), RUSTC=rustc, CARGO_NET_OFFLINE='true')
        (work / 'Cargo.toml').write_bytes(manifest)
        (work / 'Cargo.lock').write_bytes(lock)
        (work / 'src').mkdir(); (work / 'src/lib.rs').write_text('// Dependency-only workspace.\n')
        vendor = work / 'vendor'; vendor.mkdir()
        for entry, _, files, _ in packages:
            root = vendor / (entry.package + '-' + entry.version); root.mkdir()
            for name, content in files.items():
                path = root / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(content)
            (root / '.cargo-checksum.json').write_text(json.dumps({
                'package': entry.declared_integrity,
                'files': {name: hashlib.sha256(body).hexdigest() for name, body in sorted(files.items())}}))
        config = work / '.cargo'; config.mkdir()
        (config / 'config.toml').write_text('[source.crates-io]\nreplace-with="verified"\n'
                                           '[source.verified]\ndirectory="vendor"\n[net]\noffline=true\n')
        commands = [[tool, 'fetch', '--frozen', '--offline', '--locked'],
                    [tool, 'metadata', '--frozen', '--offline', '--locked', '--format-version=1']]
    # All archive/graph/integrity evidence was checked before any native process.
    version = run([*npm_prefix, '--version', *flags] if ecosystem == 'npm'
                  else [tool, '--version'], work, env)
    for command in commands:
        run(command, work, env)
    return work, version


def _verify_files(root, expected):
    actual = set()
    for path in root.rglob('*'):
        _require(not path.is_symlink(), 'Native result contains a link')
        if path.is_file():
            name = path.relative_to(root).as_posix()
            _require(name in expected and _read(path, len(expected[name])) == expected[name],
                     'Native result differs from verified archive bytes')
            actual.add(name)
        else:
            _require(path.is_dir(), 'Native result contains a special file')
    _require(actual == set(expected), 'Native result is incomplete')


def _verify_native_result(ecosystem, work, packages, inventory):
    by_key = {(entry.package, entry.version): files for entry, _, files, _ in packages}
    if ecosystem == 'npm':
        hidden = work / 'node_modules/.package-lock.json'
        if hidden.exists():
            _require(hidden.is_file() and not hidden.is_symlink(), 'Invalid npm generated lock')
            hidden.unlink()  # Native cache metadata is not part of the verified package payload.
        expected = {}
        for entry in inventory.records:
            for name, body in by_key[(entry.package, entry.version)].items():
                expected[entry.location.removeprefix('node_modules/') + '/' + name] = body
        _verify_files(work / 'node_modules', expected)
    else:
        expected = {}
        for entry, _, files, _ in packages:
            prefix = entry.package + '-' + entry.version + '/'
            expected.update({prefix + name: body for name, body in files.items()})
            expected[prefix + '.cargo-checksum.json'] = json.dumps({
                'package': entry.declared_integrity,
                'files': {name: hashlib.sha256(body).hexdigest() for name, body in sorted(files.items())}}).encode()
        _verify_files(work / 'vendor', expected)


def _scoped_dispositions(result, executions, now):
    """Closed approved graph, including the original disabled findings in evidence."""
    contexts = {}
    for entry in result.registry.inventory.records:
        key = entry.package, entry.version
        contexts.setdefault(key, []).append(hook_policy.PackageContext(
            hook_policy.ROOT, hook_policy.MANIFEST_SHA256, hook_policy.LOCK_SHA256,
            hook_policy.PROFILE, entry.location, entry.source, entry.declared_integrity))
    dispositions = []
    _require(set(hook_policy.RULES) <= contexts.keys(), 'Approved hook packages absent')
    for (name, version), locations in contexts.items():
        capabilities = executions.get((name, version))
        _require(isinstance(capabilities, dict), 'Fresh execution bindings unavailable')
        if (name, version) in hook_policy.RULES:
            accepted = hook_policy.disposition(name, version, locations, capabilities, now)
            _require(accepted is not None, 'Approved disabled hook binding changed or expired')
            dispositions.append({'finding': {'kind': 'install-capability', 'ecosystem': 'npm',
                'package': name, 'version': version, 'hooks': capabilities['install_hooks'],
                'gypfile': capabilities['gypfile']}, 'disposition': accepted,
                'contexts': [asdict(context) for context in locations]})
        else:
            _require(capabilities.get('install_hooks') == [] and capabilities.get('gypfile') is False,
                     'Unapproved execution declaration blocks acquisition')
    return dispositions


def install_locked(ecosystem, project, destination, *, manifest_sha256, lock_sha256, npm_runtime_caret=False, npm_runtime_peers=False):
    """Fresh evidence and verified archives -> fixed offline native commands.

    No serialized approval is trusted. Expected hashes are a reviewed input binding,
    not authority to bypass fresh canonical registry/age/graph/byte checks.
    Results are dependency-only workspaces, never a build/execution authorization.
    """
    try:
        _require(platform.system() == 'Linux', 'Only the tested Linux installation profile is supported')
        _require(ecosystem in ('npm', 'cargo'), 'Unsupported ecosystem')
        _require(type(npm_runtime_caret) is bool and type(npm_runtime_peers) is bool
             and (not npm_runtime_peers or npm_runtime_caret)
             and (not (npm_runtime_caret or npm_runtime_peers) or ecosystem == 'npm'),
                 'Unsupported dependency requirement profile')
        _require(all(type(value) is str and re.fullmatch('[0-9a-f]{64}', value)
                     for value in (manifest_sha256, lock_sha256)), 'Expected input hash evidence required')
        project, destination = Path(project).resolve(), Path(destination).absolute()
        scoped = project == SCOPED_NPM_ROOT.resolve()
        if scoped:
            _require(ecosystem == 'npm' and npm_runtime_caret and npm_runtime_peers
                     and manifest_sha256 == hook_policy.MANIFEST_SHA256
                     and lock_sha256 == hook_policy.LOCK_SHA256,
                     'Approved Vue installation context changed')
        _require(not destination.exists() and not destination.is_symlink()
                 and destination.parent.is_dir(), 'Output must be a new path in an existing directory')
        names = ('package.json', 'package-lock.json') if ecosystem == 'npm' else ('Cargo.toml', 'Cargo.lock')
        manifest, lock = (_read(project / name, MAX_INPUT_BYTES) for name in names)
        _require(hashlib.sha256(manifest).hexdigest() == manifest_sha256
                 and hashlib.sha256(lock).hexdigest() == lock_sha256, 'Manifest/lock differs from expected evidence')
        if ecosystem == 'npm':
            root = read_json(manifest)
            _require(isinstance(root, dict) and root.keys() <= {'name', 'version', 'dependencies', 'devDependencies'},
                     'Unsupported npm root installation mode')
            inspect = inspect_npm_registry_graph
        else:
            root = tomllib.loads(manifest.decode())
            _require(isinstance(root.get('package'), dict) and root.keys() <= {'package', 'dependencies', 'dev-dependencies', 'build-dependencies'}
                     and root['package'].keys() <= {'name', 'version', 'edition'},
                     'Unsupported Cargo root installation mode')
            inspect = inspect_cargo_registry_graph
        security = None
        if scoped:
            # The public installer must not rely on a wrapper's saved preflight.
            from security_review import require_clean_review
            security = require_clean_review(project.parents[1], npm_runtime_caret=True, npm_runtime_peers=True)
            _require(isinstance(security, dict) and security.get('findings') == [],
                     'Fresh clean security review required')
        executions = {}
        def scoped_lookup(ecosystem, name, version, **profiles):
            record = fetch_package(ecosystem, name, version, **profiles, npm_execution_bindings=True)
            executions[(name, version)] = record.execution
            return record
        lookup = scoped_lookup if scoped else fetch_package
        result = (inspect(manifest, lock, lookup=lookup, runtime_caret=npm_runtime_caret, runtime_peers=npm_runtime_peers)
                  if ecosystem == 'npm' else inspect(manifest, lock, lookup=lookup))
        _require(ecosystem != 'npm' or scoped or not any((entry.package, entry.version) in hook_policy.RULES
                                   for entry in result.registry.inventory.records),
                 'Approved hook packages require the fixed Vue context')
        _require(len(result.registry.entries) <= MAX_PACKAGES, 'Too many locked locations')
        _require(not any(set(c.entry.flags) & {'optional', 'devOptional'} for c in result.registry.entries),
                 'Optional native installation unsupported')
        qualification, dispositions, npm_command = None, [], None
        if scoped:
            # Lazy import: the qualification fixtures reuse this module's fixed mode.
            from npm_qualification import qualify_npm_mode, verify_npm_qualification
            dispositions = _scoped_dispositions(result, executions, datetime.now(timezone.utc))
            qualification = qualify_npm_mode()
            npm_command = (qualification['node']['path'], qualification['npm']['path'])
        def scoped_boundary():
            if not scoped: return
            now = datetime.now(timezone.utc)
            _require(all(now >= checked.evidence.registry.retrieved_at for checked in result.registry.entries),
                     'Clock moved backward at acquisition boundary')
            _scoped_dispositions(result, executions, now)
            verify_npm_qualification(qualification)
            require_matching_inputs(result.registry.inventory, *(_read(project / name, MAX_INPUT_BYTES) for name in names))
        packages, seen, total, expanded = [], set(), 0, 0
        for checked in result.registry.entries:
            entry = checked.entry
            key = (entry.package, entry.version)
            if key in seen: continue
            seen.add(key)
            url = entry.source if ecosystem == 'npm' else f'https://static.crates.io/crates/{entry.package}/{entry.package}-{entry.version}.crate'
            scoped_boundary()
            body = download_artifact(url)
            scoped_boundary()
            match = match_artifact_bytes(ecosystem, *key, entry.source, entry.declared_integrity, body)
            total += len(body)
            _require(total <= MAX_TOTAL_BYTES, 'Total archive bytes exceed limit')
            files = _unpack(body, 'package' if ecosystem == 'npm' else entry.package + '-' + entry.version)
            expanded += sum(len(content) for content in files.values())
            _require(expanded <= MAX_TOTAL_BYTES, 'Total expanded bytes exceed limit')
            graph = result.graph
            if ecosystem == 'npm':
                pins = set(dict(graph.declarations)[entry.location])
            else: pins = {child for parent, child in graph.edges if parent == key}
            peers = dict(graph.peer_declarations).get(entry.location, ()) if ecosystem == 'npm' else ()
            _archive_manifest(ecosystem, entry, files, pins, peers, npm_runtime_caret=npm_runtime_caret,
                              npm_runtime_peers=npm_runtime_peers,
                              execution=executions.get(key) if scoped else None,
                              artifact=checked.evidence.artifact if scoped else None)
            packages.append((entry, body, files, match))
        boundary = datetime.now(timezone.utc)
        _require(all(boundary >= c.evidence.registry.retrieved_at for c in result.registry.entries),
                 'Clock moved backward before native boundary')
        require_matching_inputs(result.registry.inventory, *(_read(project / name, MAX_INPUT_BYTES) for name in names))
        # Stage a frozen copy: changes to original inputs during installation cannot change native inputs.
        with tempfile.TemporaryDirectory(prefix='dm-dependencies-', dir=destination.parent) as temp:
            stage = Path(temp)
            scoped_boundary()
            work, version = (_materialize(ecosystem, stage, packages, manifest, lock, npm_command=npm_command, boundary=scoped_boundary)
                             if scoped else _materialize(ecosystem, stage, packages, manifest, lock))
            scoped_boundary()
            require_matching_inputs(result.registry.inventory, *(_read(work / name, MAX_INPUT_BYTES) for name in names))
            _verify_native_result(ecosystem, work, packages, result.registry.inventory)
            gate_hash = hashlib.sha256()
            source_root = Path(__file__).parent
            gate_sources = [*source_root.glob('dependency_*.py'), source_root / 'native_process.py']
            if scoped:
                gate_sources.extend((source_root / 'vue_hook_disposition.py', source_root / 'npm_qualification.py'))
            for source in sorted(gate_sources):
                gate_hash.update(source.name.encode() + b'\0' + source.read_bytes())
            report = {'gate_sha256': gate_hash.hexdigest(), 'ecosystem': ecosystem, 'mode': 'offline-no-package-execution',
                      'manifest_sha256': manifest_sha256, 'lock_sha256': lock_sha256,
                      'tool': version, 'python': platform.python_version(),
                      'platform': platform.platform(), 'artifacts': [
                          {'package': e.package, 'version': e.version, 'sha256': m.sha256,
                           'source': e.source, 'integrity': e.declared_integrity,
                           'metadata_endpoint': c.evidence.registry.endpoint,
                           'published_at': c.evidence.registry.metadata.published_at.isoformat(),
                           'checked_at': c.evidence.registry.retrieved_at.isoformat()}
                          for e, _, _, m in packages for c in result.registry.entries if c.entry == e]}
            if scoped:
                report['security'] = security
                report['finding_dispositions'] = dispositions
                report['npm_qualification'] = qualification
            if ecosystem == 'npm':
                report['npm_selection'] = {'root_dev': True, 'installed_package_dev': False}
                report['npm_requirement_profile'] = ('stable-runtime-caret-peers-v1' if npm_runtime_peers else
                                                     'stable-runtime-caret-v1' if npm_runtime_caret else 'exact-v1')
            (work / 'dependency-evidence.json').write_text(json.dumps(report, indent=2) + '\n')
            _require(not destination.exists(), 'Output appeared during installation')
            work.rename(destination)
            return report
    except InstallRejected:
        raise
    except (OSError, ValueError, KeyError, TypeError, RecursionError, tarfile.TarError,
            URLError, HTTPException, EOFError, subprocess.SubprocessError):
        raise InstallRejected('Dependency evidence or native materialization rejected') from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ecosystem', choices=('npm', 'cargo'))
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--manifest-sha256', required=True)
    parser.add_argument('--lock-sha256', required=True)
    parser.add_argument('--npm-runtime-caret', action='store_true')
    parser.add_argument('--npm-runtime-peers', action='store_true')
    args = parser.parse_args()
    try:
        report = install_locked(args.ecosystem, args.project, args.output,
                                manifest_sha256=args.manifest_sha256, lock_sha256=args.lock_sha256,
                                npm_runtime_caret=args.npm_runtime_caret, npm_runtime_peers=args.npm_runtime_peers)
    except InstallRejected as error:
        print('BLOCKED: ' + str(error), file=sys.stderr)
        return 1
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
