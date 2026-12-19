"""Observe existing Rust target files without starting a tool or downloading anything."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat

TARGET = 'wasm32-unknown-unknown'
MAX_FILE_BYTES = 64 * 1024 * 1024
MAX_TOTAL_BYTES = 256 * 1024 * 1024


class PreflightRejected(ValueError):
    """The existing target/tool paths cannot support even a file-presence observation."""


def _require(condition, message="Existing regular physical Rust toolchain/target files required; no installation attempted"):
    if not condition:
        raise PreflightRejected(message)


def _regular(path, *, executable=False):
    _require(not any(p.is_symlink() for p in (path, *path.parents)))
    info = path.stat()
    _require(stat.S_ISREG(info.st_mode) and 0 < info.st_size <= MAX_FILE_BYTES
             and (not executable or os.access(path, os.X_OK)))
    return info.st_size


def _hash(path):
    size = _regular(path)
    with path.open('rb') as stream:
        body = stream.read(MAX_FILE_BYTES + 1)
    _require(len(body) == size)
    return hashlib.sha256(body).hexdigest()


def inspect_target(binary_directory):
    """Presence/hash observation only, never tool identity, ABI or execution approval.

    The bounded physical rustup-toolchain directory layout is expected. Missing
    layouts are rejected, not repaired. All observed paths are read, never run.
    """
    try:
        binary = Path(binary_directory).absolute()
        _require(binary.name == 'bin' and binary.is_dir()
                 and not any(p.is_symlink() for p in (binary, *binary.parents)))
        tools = {name: binary / name for name in ('cargo', 'rustc')}
        total = sum(_regular(path, executable=True) for path in tools.values())
        target = binary.parent / 'lib/rustlib' / TARGET / 'lib'
        _require(target.is_dir(), 'WASM target directory unavailable; no installation attempted')
        _require(not any(p.is_symlink() for p in (target, *target.parents)),
                 'Linked WASM target directory rejected; no installation attempted')
        files = []
        for path in target.iterdir():
            files.append(path)
            _require(len(files) <= 128)
            total += _regular(path)
            _require(total <= MAX_TOTAL_BYTES)
        _require(all(any(path.name.startswith('lib' + name + '-') and path.suffix == '.rlib'
                         for path in files) for name in ('core', 'alloc', 'std', 'compiler_builtins')))
        return {'status': 'target-files-present-not-build-proof', 'target': TARGET,
                'tool_directory': str(binary), 'tools': {name: _hash(path) for name, path in tools.items()},
                'target_files': {path.name: _hash(path) for path in sorted(files)}}
    except PreflightRejected:
        raise
    except (OSError, TypeError, ValueError):
        raise PreflightRejected('Existing Rust toolchain/target observation rejected; no installation attempted') from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rust-bin', type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(inspect_target(args.rust_bin), sort_keys=True))
        return 0
    except PreflightRejected as error:
        print('BLOCKED: ' + str(error)); return 1


if __name__ == '__main__': raise SystemExit(main())
