"""Qualify one fixed private first-party WASM compile/link operation, never a Worker."""
import argparse
from datetime import datetime, timezone
import hashlib
from http.client import HTTPException
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import stat
import tempfile
import time

from cargo_candidate_graph import TOOL_HASHES
from cargo_metadata_fixture import _tools
from dependency_metadata import validate_check_clock
from native_process import NativeProcessRejected, run_captured
import rust_component as component
import rust_std_findings as findings
import rust_toolchain_observation as observation

CARGO_COMMIT = '3acc79c0c841844675bc53a605922dbfc441e750'
LINKER_RECORD = {'status': 'physical-elf-file-observed-not-execution-approval',
                 'relative_path': observation.LINKER.as_posix(), 'bytes': 11880816,
                 'sha256': '120244daa0405182e67b8057e49b553695f9f44f9aff09e885d82c305e32ff61'}
CORE_HASHES = {'crates/domain/Cargo.toml': 'ed166c8f7366920550e1ba32af0ece99395e809571edbab0ef0a90949fb5c284',
               'crates/domain/src/lib.rs': '29bc3b4bc70218b4b08a6d2c2a42fd68b96c288a3568ef2cea12f15320bb7c9a'}
NEGATIVE = b'compile_error!("fixed private first-party negative probe");\n'
EXPORT = b'''use dungeon_mastery_domain::{health_check, HealthStatus};
#[no_mangle]
pub extern "C" fn foundation_health_probe() -> u32 {
    match health_check() { HealthStatus::Healthy => 200 }
}
'''
MAX_WASM = 16 * 1024 * 1024
MAX_SECONDS = 300
MAX_PROCESS = 30
MAX_OUTPUT = 16384
PREFIX = component.COMPONENT + '/lib/rustlib/' + component.TARGET + '/lib/'


class ProbeRejected(ValueError):
    """No qualification; only fixed stage names may escape."""


def _require(condition):
    if not condition:
        raise ProbeRejected('Fixed private WASM probe rejected')


def _now():
    return datetime.now(timezone.utc)


def _hash(body):
    return hashlib.sha256(body).hexdigest()


def _physical_path(path):
    _require(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)))


def _regular_bytes(path, limit):
    _physical_path(path)
    before = path.stat()
    _require(stat.S_ISREG(before.st_mode) and 0 < before.st_size <= limit)
    with path.open('rb') as source:
        body = source.read(limit + 1)
    _physical_path(path)
    after = path.stat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    _require(len(body) == before.st_size
             and all(getattr(before, field) == getattr(after, field) for field in fields))
    return body


def _provided(cargo, rustc):
    """Unknown tools reject before any process/provider lookup."""
    _require(platform.system() == 'Linux')
    tools = _tools(cargo, rustc)
    for path in tools.values(): observation._physical(path)
    _require({name: observation._fingerprint(path) for name, path in tools.items()} == TOOL_HASHES)
    return tools


def _snapshot(tools):
    _require(_provided(tools['cargo'], tools['rustc']) == tools)
    sysroot = tools['rustc'].parent.parent
    _physical_path(sysroot)
    linker = observation.inspect_linker(sysroot)
    _require(linker == LINKER_RECORD)
    target = sysroot/'lib/rustlib'/component.TARGET/'lib'
    _physical_path(target)
    _require(not target.exists())
    return {'tools': dict(TOOL_HASHES), 'sysroot': str(sysroot), 'linker': linker,
            'target_directory_present': False}


def _core_inputs():
    root = Path(__file__).resolve().parents[1]
    inputs = {name: _regular_bytes(root/name, 65536) for name in CORE_HASHES}
    _require({name: _hash(body) for name, body in inputs.items()} == CORE_HASHES)
    return inputs


def _checkpoint(started, deadline):
    checked = validate_check_clock(_now())
    _require(checked >= started and time.monotonic() < deadline)
    return checked


def _timestamp(value):
    _require(type(value) is str and len(value) <= 64)
    return validate_check_clock(datetime.fromisoformat(value))


def _check_observation(report, snapshot, started, checked):
    _require(type(report) is dict
             and report.get('profile') == 'provided-rust-self-report-and-file-observation-not-build-approval'
             and all(report.get(name) == value for name, value in snapshot.items())
             and report.get('target') == component.TARGET and report.get('private_outputs_absent') is True
             and started <= _timestamp(report['checked_at']) <= checked)
    versions = report['self_reported_versions']
    _require(type(versions) is dict and all(type(versions.get(name)) is dict for name in ('cargo', 'rustc')))
    _require(all(versions[name].get('release') == component.VERSION
                 and versions[name].get('host') == observation.HOST for name in ('cargo', 'rustc'))
             and versions['cargo'].get('commit-hash') == CARGO_COMMIT
             and versions['rustc'].get('commit-hash') == component.RUST_COMMIT
             and versions['rustc'].get('LLVM version') == '23.1.5')


def _review_std(started, deadline):
    report = findings.review()
    checked = _checkpoint(started, deadline)
    _require(type(report) is dict
             and report.get('profile') == 'fixed-std-findings-and-source-readiness-not-install-approval'
             and report.get('version') == component.VERSION and report.get('channel') == 'stable'
             and report.get('target') == component.TARGET
             and report.get('findings') == findings.classify(component.VERSION, 'stable', component.TARGET)
             and type(report.get('findings')) is list and len(report['findings']) == 6
             and [row.get('id') for row in report['findings']] == list(findings.IDS)
             and all(row.get('status') in ('addressed', 'not-applicable') for row in report['findings'])
             and started <= _timestamp(report['started_at']) <= _timestamp(report['checked_at']) <= checked)
    source = report['sources']
    _require(type(source) is dict and source.get('content_tree_sha') == findings.CONTENT_SHA
             and source.get('std_blob_shas') == findings.STD_BLOBS
             and source.get('rustsec_record_sha') == findings.RUSTSEC_SHA
             and type(source.get('tree_entries')) is int and 0 < source['tree_entries'] <= 4096)
    responses = report['source_responses']
    _require(type(responses) is list and len(responses) == 2)
    for row, endpoint in zip(responses, (findings.BLOG_URL, findings.RUSTSEC_URL)):
        _require(type(row) is dict and row.get('endpoint') == endpoint
                 and type(row.get('sha256')) is str and re.fullmatch('[0-9a-f]{64}', row['sha256']))
    return report


def _write_libraries(root, libraries):
    """Private fixture-testable writer, not public admission or a generic installer."""
    _physical_path(root)
    _require(root.is_dir() and stat.S_IMODE(root.stat().st_mode) == 0o700
             and not any(root.iterdir()) and type(libraries) is dict and 0 < len(libraries) <= 256)
    selected = []
    for name, body in libraries.items():
        _require(type(name) is str and name.startswith(PREFIX) and '\\' not in name
                 and not any(ord(c) < 32 or ord(c) == 127 for c in name))
        relative = name[len(PREFIX):]
        parts = relative.split('/')
        _require(all(p not in ('', '.', '..') and len(p.encode()) <= 255 for p in parts)
                 and (len(parts) == 1 or len(parts) == 2 and parts[0] == 'self-contained')
                 and PurePosixPath(relative).suffix in ('.rlib', '.rmeta', '.a', '.o')
                 and type(body) is bytes and 0 < len(body) <= component.MAX_MEMBER)
        selected.append((root/'lib/rustlib'/component.TARGET/'lib'/relative, body))
    _require(sum(len(body) for _, body in selected) <= component.MAX_EXPANDED)
    # Validate the entire batch before the first directory/file write.
    for path, body in selected:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with path.open('xb') as target:
            os.chmod(path, 0o600)
            target.write(body)
    _require(all(_regular_bytes(path, component.MAX_MEMBER) == body for path, body in selected))


def _execute(root, tools, inputs, started, deadline):
    work = root/'project'; home = root/'home'; tmp = root/'tmp'; cargo_home = root/'cargo-home'
    for path in (work, home, tmp, cargo_home): path.mkdir(mode=0o700)
    sources = {'invalid.rs': NEGATIVE, 'core.rs': inputs['crates/domain/src/lib.rs'], 'export.rs': EXPORT}
    for name, body in sources.items():
        path = work/name
        with path.open('xb') as output: output.write(body)
        path.chmod(0o600)
    env = {'PATH': str(tools['rustc'].parent)+os.pathsep+os.defpath, 'HOME': str(home),
           'TMPDIR': str(tmp), 'CARGO_HOME': str(cargo_home), 'CARGO_TARGET_DIR': str(root/'target'),
           'LANG': 'C.UTF-8'}
    linker = tools['rustc'].parent.parent/observation.LINKER
    common = [str(tools['rustc']), '--target', component.TARGET, '--edition', '2021',
              '--sysroot', str(root), '-C', 'linker='+str(linker), '-C', 'panic=abort', '-C', 'debuginfo=0']
    commands = [common+['--crate-type', 'rlib', '--crate-name', 'private_negative', str(work/'invalid.rs'), '-o', str(work/'invalid.rlib')],
                common+['--crate-type', 'rlib', '--crate-name', 'dungeon_mastery_domain', str(work/'core.rs'), '-o', str(work/'libdungeon_mastery_domain.rlib')],
                common+['--crate-type', 'cdylib', '--crate-name', 'private_health_probe', str(work/'export.rs'),
                        '--extern', 'dungeon_mastery_domain='+str(work/'libdungeon_mastery_domain.rlib'), '-o', str(work/'health.wasm')]]
    def run(command):
        _checkpoint(started, deadline)
        result = run_captured(command, cwd=work, env=env,
                              timeout=min(MAX_PROCESS, max(0.001, deadline-time.monotonic())),
                              max_output_bytes=MAX_OUTPUT, strip_output=False)
        _checkpoint(started, deadline)
        return result
    try:
        run(commands[0])
    except NativeProcessRejected as error:
        _require(error.reason == 'exit')
        _checkpoint(started, deadline)
    else:
        raise ProbeRejected('Fixed private WASM negative unexpectedly passed')
    _checkpoint(started, deadline)
    run(commands[1])
    rlib = _regular_bytes(work/'libdungeon_mastery_domain.rlib', MAX_WASM)
    run(commands[2])
    wasm = _regular_bytes(work/'health.wasm', MAX_WASM)
    _require(len(wasm) > 8 and wasm.startswith(b'\0asm\x01\0\0\0'))
    _require(all(_regular_bytes(work/name, 65536) == body for name, body in sources.items()))
    return {'commands': commands, 'expected_invalid_source': 'rejected-by-native-exit',
            'rlib_sha256': _hash(rlib), 'wasm_sha256': _hash(wasm), 'wasm_bytes': len(wasm),
            'probe_sources': {name: _hash(body) for name, body in sources.items()}}


def qualify(cargo, rustc):
    """Fresh whole fixed gate and disposable compile/link; accepts no saved permit."""
    stage = 'provided tools'
    try:
        started = validate_check_clock(_now()); deadline = time.monotonic()+MAX_SECONDS
        tools = _provided(cargo, rustc)
        before = _snapshot(tools)
        stage = 'provided observation'
        observed = observation.observe(tools['cargo'], tools['rustc'])
        _check_observation(observed, before, started, _checkpoint(started, deadline))
        stage = 'core inputs'; inputs = _core_inputs()
        stage = 'std findings'; first_std = _review_std(started, deadline)
        stage = 'component metadata'
        release = component._read(component.RELEASE_URL, component.MAX_METADATA)
        _checkpoint(started, deadline)
        manifest = component._read(component.MANIFEST_URL, component.MAX_METADATA)
        metadata_checked = _checkpoint(started, deadline)
        component.inspect_metadata(release, manifest, metadata_checked)
        stage = 'component bytes'
        archive = component._read(component.ARTIFACT_URL, component.MAX_ARCHIVE)
        _require(type(archive) is bytes and _hash(archive) == component.ARTIFACT_SHA256)
        _checkpoint(started, deadline)
        stage = 'component inventory'
        inventory, libraries = component._validated_archive(archive)
        _require(len(libraries) == 54 and inventory['library_files'] == {n:_hash(b) for n,b in libraries.items()})
        stage = 'prewrite source freshness'; final_std = _review_std(started, deadline)
        _require(_timestamp(final_std['started_at']) >= _timestamp(first_std['checked_at']))
        stage = 'prewrite bindings'
        prewrite_checked = _checkpoint(started, deadline)
        _require(prewrite_checked >= metadata_checked)
        component.inspect_metadata(release, manifest, prewrite_checked)
        _require(_snapshot(tools) == before and _core_inputs() == inputs)
        _checkpoint(started, deadline)
        stage = 'private materialization'
        with tempfile.TemporaryDirectory(prefix='dm-private-rust-wasm-') as temp:
            root = Path(temp)
            _write_libraries(root, libraries)
            stage = 'private compile and link'
            execution = _execute(root, tools, inputs, started, deadline)
            stage = 'final bindings'
            _require(_snapshot(tools) == before and _core_inputs() == inputs)
            checked = _checkpoint(started, deadline)
            _require(checked >= prewrite_checked)
        stage = 'private cleanup'; _require(not root.exists() and not root.is_symlink())
        return {'profile': 'fixed-private-first-party-wasm-compile-link-not-sdk-or-runtime',
                'started_at': started.isoformat(), 'checked_at': checked.isoformat(), 'cleanup': 'removed',
                'tools': before, 'provided_observation': observed, 'core_inputs': dict(CORE_HASHES),
                'std_sources_before': first_std, 'std_sources_before_write': final_std,
                'component': {'version': component.VERSION, 'target': component.TARGET,
                              'compiler_commit': component.RUST_COMMIT, 'manifest_sha256': component.MANIFEST_SHA256,
                              'artifact_url': component.ARTIFACT_URL, 'artifact_sha256': component.ARTIFACT_SHA256,
                              'published_at': component.PUBLISHED, 'release_url': component.RELEASE_URL,
                              'release_response_sha256': _hash(release),
                              'metadata_checked_at': metadata_checked.isoformat(),
                              'prewrite_checked_at': prewrite_checked.isoformat(), **inventory}, **execution}
    except (OSError, HTTPException, ValueError, TypeError, KeyError, RecursionError, OverflowError):
        raise ProbeRejected('Fixed private WASM probe rejected: '+stage) from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cargo', required=True, type=Path)
    parser.add_argument('--rustc', required=True, type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(qualify(args.cargo, args.rustc), sort_keys=True)); return 0
    except ProbeRejected as error:
        print('BLOCKED: '+str(error)); return 1


if __name__ == '__main__': raise SystemExit(main())
