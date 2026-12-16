"""Run fixed native Rust quality checks for a dependency-free library snapshot."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import tempfile
import tomllib

from dependency_graph import inspect_cargo_edges
from dependency_locks import MAX_INPUT_BYTES

TOOLS = ('cargo', 'rustc', 'rustfmt', 'rustdoc', 'cargo-fmt', 'cargo-clippy', 'clippy-driver')
MAX_FILES = 128
MAX_SOURCE_BYTES = 8 * 1024 * 1024


class CheckRejected(ValueError):
    """The selected input/toolchain/check cannot produce a successful result."""


def _require(condition, message):
    if not condition:
        raise CheckRejected(message)


def _read(path):
    _require(path.is_file() and not path.is_symlink(), 'Required regular file unavailable')
    with path.open('rb') as stream:
        body = stream.read(MAX_INPUT_BYTES + 1)
    _require(len(body) <= MAX_INPUT_BYTES, 'Source/input file exceeds limit')
    return body


def _snapshot(root):
    _require(not any((root / name).exists() or (root / name).is_symlink() for name in
                     ('.cargo', 'build.rs', 'rust-toolchain', 'rust-toolchain.toml',
                      '.rustfmt.toml', 'rustfmt.toml')), 'Unsupported build/toolchain configuration')
    inputs = {name: _read(root / name) for name in ('Cargo.toml', 'Cargo.lock')}
    graph = inspect_cargo_edges(inputs['Cargo.toml'], inputs['Cargo.lock'])
    _require(not graph.inventory.records, 'External dependencies require a separately approved build profile')
    manifest = tomllib.loads(inputs['Cargo.toml'].decode())
    _require(manifest.keys() <= {'package', 'dependencies', 'dev-dependencies', 'build-dependencies'}
             and manifest['package'].keys() <= {'name', 'version', 'edition'}
             and manifest['package'].get('edition') == '2021', 'Unsupported native library profile')
    _require((root / 'src/lib.rs').is_file(), 'Native library src/lib.rs required')
    for scope in ('src', 'tests', 'examples', 'benches'):
        folder = root / scope
        _require(not folder.is_symlink(), 'Linked source directory rejected')
        if not folder.exists(): continue
        for path in folder.rglob('*'):
            _require(not path.is_symlink(), 'Linked source rejected')
            if path.is_dir(): continue
            _require(path.suffix == '.rs', 'Only regular Rust source files are supported')
            inputs[path.relative_to(root).as_posix()] = _read(path)
            _require(len(inputs) <= MAX_FILES, 'Too many input files')
    _require(sum(map(len, inputs.values())) <= MAX_SOURCE_BYTES, 'Source snapshot exceeds limit')
    return inputs


def _tools():
    found = {}
    for name in TOOLS:
        located = shutil.which(name)
        _require(located, 'Missing preinstalled tool: ' + name)
        path = Path(located).resolve()
        _require(path.is_file() and os.access(path, os.X_OK) and path.name != 'rustup',
                 'Physical executable required, not a rustup shim: ' + name)
        found[name] = path
    _require(len({p.parent for p in found.values()}) == 1, 'Mixed native toolchain directories rejected')
    return found


def _run(command, stage, cwd, env):
    with tempfile.TemporaryFile() as output:
        result = subprocess.run(command, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                                stdout=output, stderr=output, check=False, timeout=120)
        _require(result.returncode == 0, 'Rust check failed: ' + stage)
        _require(output.tell() <= 2 * 1024 * 1024, 'Rust output exceeds limit: ' + stage)
        output.seek(0)
        return output.read().decode('utf-8').strip()


def _fingerprint(path):
    with path.open('rb') as binary:
        return hashlib.file_digest(binary, 'sha256').hexdigest()


def check_rust(project):
    """No download/resolution/install. Execute reviewed first-party fixture/library tests.

    This profile rejects third-party dependencies and build configuration; it is
    not the dependency install gate or a sandbox for untrusted Rust source.
    """
    try:
        _require(platform.system() == 'Linux', 'Only the Linux native profile is tested')
        root = Path(project).resolve()
        inputs = _snapshot(root)  # Reject unsupported dependencies before tool discovery/probes.
        tools = _tools()
        with tempfile.TemporaryDirectory(prefix='dm-rust-check-') as temp:
            base = Path(temp); work = base / 'project'; work.mkdir(); home = base / 'home'; home.mkdir()
            for ancestor in (work, *work.parents):
                _require(not (ancestor / 'Cargo.toml').exists()
                         and not any((ancestor / '.cargo' / n).exists() or (ancestor / '.cargo' / n).is_symlink()
                                     for n in ('config', 'config.toml')),
                         'Ancestor Cargo configuration rejected')
            for name, body in inputs.items():
                path = work / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(body)
            env = {'PATH': str(tools['cargo'].parent) + os.pathsep + os.defpath,
                   'HOME': str(home), 'CARGO_HOME': str(home / 'cargo'), 'CARGO_NET_OFFLINE': 'true',
                   'RUSTC': str(tools['rustc']), 'RUSTDOC': str(tools['rustdoc']),
                   'RUSTFMT': str(tools['rustfmt']), 'TMPDIR': temp, 'LANG': 'C.UTF-8'}
            versions = {name: _run([str(tools[name]), '--version'], 'version-' + name, work, env)
                        for name in ('cargo', 'rustc', 'rustfmt')}
            commands = (
                ('format', ['fmt', '--all', '--', '--check']),
                ('clippy', ['clippy', '--frozen', '--offline', '--locked', '--all-targets', '--', '-D', 'warnings']),
                ('test', ['test', '--frozen', '--offline', '--locked', '--all-targets']),
                ('doctest', ['test', '--frozen', '--offline', '--locked', '--doc']),
            )
            for stage, arguments in commands:
                _run([str(tools['cargo']), *arguments], stage, work, env)
                _require(_snapshot(work) == inputs, 'Native command changed the source/lock snapshot')
            _require(_snapshot(root) == inputs, 'Original inputs changed during checks')
            return {'profile': 'linux-native-dependency-free-library-2021', 'versions': versions,
                    'tools': {name: _fingerprint(path) for name, path in tools.items()},
                    'files': {name: hashlib.sha256(body).hexdigest() for name, body in sorted(inputs.items())},
                    'stages': [stage for stage, _ in commands]}
    except CheckRejected:
        raise
    except (OSError, ValueError, KeyError, TypeError, RecursionError, subprocess.SubprocessError):
        raise CheckRejected('Native Rust input/tool/check unavailable or rejected') from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    args = parser.parse_args()
    try:
        report = check_rust(args.project)
    except CheckRejected as error:
        print('BLOCKED: ' + str(error))
        return 1
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
