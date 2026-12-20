"""Observe fixed provided tool metadata/files; never install, compile or approve."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import stat
import tempfile

from cargo_candidate_graph import TOOL_HASHES
from cargo_metadata_fixture import _tools, FixtureRejected
from native_process import run_captured, NativeProcessRejected
from rust_component import RUST_COMMIT, TARGET

HOST = 'x86_64-unknown-linux-gnu'
MAX_OUTPUT = 16384
MAX_TOOL = 256 * 1024 * 1024
LINKER = Path('lib/rustlib') / HOST / 'bin/rust-lld'
HEADERS = {'cargo': 'cargo 1.100.1 (3acc79c0c 2026-11-05)',
           'rustc': 'rustc 1.100.1 (20ddd0171 2026-11-25)'}


class ObservationRejected(ValueError):
    """Fixed failure only; never forward tool/environment text."""


def _require(value):
    if not value:
        raise ObservationRejected('Provided Rust toolchain observation rejected')


def parse_versions(tool, text):
    """Strict data fixture/parser interface; self-reports do not attest linkage."""
    try:
        _require(tool in HEADERS and type(text) is str and 0 < len(text) <= MAX_OUTPUT
                 and all(c == '\n' or 32 <= ord(c) <= 126 for c in text))
        lines = text.removesuffix('\n').split('\n')
        _require(1 < len(lines) <= 16 and lines[0] == HEADERS[tool])
        required = {'release', 'commit-hash', 'commit-date', 'host'}
        allowed = required | ({'libgit2', 'libcurl', 'ssl', 'os'} if tool == 'cargo'
                              else {'binary', 'LLVM version'})
        if tool == 'rustc': required |= {'binary', 'LLVM version'}
        fields = {}
        for line in lines[1:]:
            key, sep, value = line.partition(': ')
            _require(sep and key in allowed and key not in fields and 0 < len(value) <= 1024
                     and value == value.strip())
            fields[key] = value
        _require(required <= fields.keys() and fields['release'] == '1.100.1'
                 and fields['host'] == HOST)
        if tool == 'rustc':
            _require(fields['binary'] == 'rustc' and fields['commit-hash'] == RUST_COMMIT
                     and fields['commit-date'] == '2026-11-25'
                     and re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', fields['LLVM version']))
        else:
            _require(re.fullmatch(r'3acc79c0c[0-9a-f]{31}', fields['commit-hash'])
                     and fields['commit-date'] == '2026-11-05')
            fields['libraries'] = {n: fields.pop(n, 'not-self-reported')
                                   for n in ('libgit2', 'libcurl', 'ssl')}
            fields.pop('os', None)
        return fields
    except ObservationRejected:
        raise
    except (ValueError, TypeError, KeyError):
        raise ObservationRejected('Provided Rust version record rejected') from None


def _physical(path):
    _require(not any(p.is_symlink() for p in (path, *path.parents)))
    info = path.stat()
    _require(stat.S_ISREG(info.st_mode) and 0 < info.st_size <= MAX_TOOL
             and os.access(path, os.X_OK))
    with path.open('rb') as stream: _require(stream.read(4) == b'\x7fELF')
    return info.st_size


def _fingerprint(path):
    digest = hashlib.sha256(); count = 0
    with path.open('rb') as stream:
        while chunk := stream.read(1024 * 1024):
            count += len(chunk); _require(count <= MAX_TOOL); digest.update(chunk)
    return digest.hexdigest()


def inspect_linker(sysroot):
    """Fixed path only, no invocation; unsupported/missing is not repair authority."""
    path = Path(sysroot) / LINKER
    try:
        if any(p.is_symlink() for p in (path, *path.parents)):
            return {'status': 'unsupported'}
        if not path.exists(): return {'status': 'missing'}
        size = _physical(path)
        digest = hashlib.sha256(); count = 0
        with path.open('rb') as stream:
            while chunk := stream.read(1024 * 1024):
                count += len(chunk); _require(count <= MAX_TOOL); digest.update(chunk)
        _require(count == size)
        return {'status': 'physical-elf-file-observed-not-execution-approval',
                'relative_path': LINKER.as_posix(), 'bytes': size, 'sha256': digest.hexdigest()}
    except (OSError, ValueError, TypeError):
        return {'status': 'unsupported'}


def _check_ancestors(work):
    for ancestor in (work, *work.parents):
        _require(not (ancestor / '.cargo').is_symlink())
        for name in ('Cargo.toml', '.cargo/config', '.cargo/config.toml'):
            path = ancestor / name
            _require(not path.exists() and not path.is_symlink())


def observe(cargo, rustc):
    """Explicit provided-binary observation; no saved approval or caller commands."""
    stage = 'provided tools'
    try:
        _require(platform.system() == 'Linux')
        tools = _tools(cargo, rustc)
        for path in tools.values(): _physical(path)
        hashes = {name: _fingerprint(path) for name, path in tools.items()}
        _require(hashes == TOOL_HASHES)
        sysroot = tools['rustc'].parent.parent
        _require(len(str(sysroot)) <= 4096 and all(32 <= ord(c) <= 126 for c in str(sysroot)))
        linker = inspect_linker(sysroot)
        target = sysroot / 'lib/rustlib' / TARGET / 'lib'
        # Presence only; it does not validate target files or follow them for reads.
        target_present = not any(p.is_symlink() for p in (target, *target.parents)) and target.is_dir()
        with tempfile.TemporaryDirectory(prefix='dm-toolchain-observe-') as temp:
            base = Path(temp); work = base / 'project'; home = base / 'home'; cargo_home = base / 'cargo-home'
            for path in (work, home, cargo_home): path.mkdir()
            _check_ancestors(work)
            env = {'PATH': str(tools['cargo'].parent) + os.pathsep + os.defpath,
                   'HOME': str(home), 'CARGO_HOME': str(cargo_home), 'RUSTC': str(tools['rustc']),
                   'CARGO_TARGET_DIR': str(base / 'target'), 'TMPDIR': temp, 'LANG': 'C.UTF-8'}
            def run(command):
                return run_captured(command, cwd=work, env=env, timeout=30,
                                    max_output_bytes=MAX_OUTPUT, strip_output=False)
            versions = {}
            for name in ('cargo', 'rustc'):
                stage = {'cargo': 'cargo self-report', 'rustc': 'rustc self-report'}[name]
                versions[name] = parse_versions(name, run([str(tools[name]), '--version', '--verbose']))
            stage = 'sysroot'
            printed = run([str(tools['rustc']), '--print=sysroot'])
            _require(printed.removesuffix('\n') == str(sysroot))
            stage = 'private outputs'
            _require(set(base.rglob('*')) == {work, home, cargo_home}
                     and not any(p.is_symlink() for p in base.rglob('*')))
        stage = 'tool drift'
        for path in tools.values(): _physical(path)
        _require(all(_fingerprint(path) == hashes[name] for name, path in tools.items()))
        stage = 'linker drift'
        _require(inspect_linker(sysroot) == linker)
        return {'profile': 'provided-rust-self-report-and-file-observation-not-build-approval',
                'checked_at': datetime.now(timezone.utc).isoformat(),
                'tools': hashes, 'self_reported_versions': versions, 'sysroot': str(sysroot),
                'linker': linker, 'target': TARGET, 'target_directory_present': target_present,
                'private_outputs_absent': True}
    except (OSError, ValueError, TypeError, KeyError, FixtureRejected, NativeProcessRejected):
        raise ObservationRejected('Provided Rust toolchain observation rejected: ' + stage) from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cargo', required=True, type=Path)
    parser.add_argument('--rustc', required=True, type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(observe(args.cargo, args.rustc), sort_keys=True)); return 0
    except ObservationRejected as error:
        print('BLOCKED: ' + str(error)); return 1


if __name__ == '__main__': raise SystemExit(main())
