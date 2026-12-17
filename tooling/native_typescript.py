"""Fresh-gated compiler checks for reviewed standalone, dependency-free TS sources."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import tempfile

from dependency_install import InstallRejected, install_locked
from native_process import NativeProcessRejected, run_captured
from security_review import ReviewRejected, require_clean_review
from toolchain_inputs import verify_inputs

MANIFEST_SHA256 = 'd2a8bd8356339465eeb38f5be77d7de0ae5948468169320c1c876657cb3a12e7'
LOCK_SHA256 = '8b4f6d5ab334b06b20110736f28b17b403120730a9f4bb46505d68f9b0186d47'
TOOLING = Path(__file__).resolve().parent
MAX_FILES = 128
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_SOURCE_BYTES = 8 * 1024 * 1024


class CheckRejected(ValueError):
    """The selected inputs/toolchain/check cannot produce a successful result."""


class InvocationRejected(CheckRejected):
    """Fatal invocation boundary/integrity failure, never an expected source failure."""


@contextmanager
def _guarded(boundary):
    boundary()
    try:
        yield
    finally:
        boundary()


def _require(condition, message):
    if not condition:
        raise CheckRejected(message)


def _read(path):
    _require(path.is_file() and not path.is_symlink(), 'Required regular file unavailable')
    with path.open('rb') as stream:
        data = stream.read(MAX_FILE_BYTES + 1)
    _require(len(data) <= MAX_FILE_BYTES, 'Source/input file exceeds limit')
    return data


def verify_toolchain():
    """Check only reviewed literal input bindings; this is not install approval."""
    try:
        return verify_inputs(TOOLING / 'typescript', MANIFEST_SHA256, LOCK_SHA256)
    except (OSError, ValueError):
        raise CheckRejected('Toolchain input differs from reviewed binding') from None


def _snapshot(root):
    _require(root.is_dir() and not root.is_symlink(), 'Regular source directory required')
    inputs = {}
    for path in root.rglob('*'):
        _require(not path.is_symlink(), 'Linked source rejected')
        name = path.relative_to(root).as_posix()
        _require(re.fullmatch(r'[A-Za-z0-9_./-]+', name) and not any(
            part.startswith('.') for part in path.relative_to(root).parts), 'Unsupported source path')
        if path.is_dir():
            continue
        _require(path.suffix == '.ts' and not path.name.endswith('.d.ts'),
                 'Only standalone TypeScript sources are supported; no package/config/assets')
        data = _read(path); data.decode('utf-8', errors='strict')
        inputs[name] = data
        _require(len(inputs) <= MAX_FILES, 'Too many input files')
    _require(sum(map(len, inputs.values())) <= MAX_SOURCE_BYTES, 'Source snapshot exceeds limit')
    _require(any(name.endswith('.test.ts') for name in inputs), 'At least one .test.ts required')
    return inputs


def _node():
    located = shutil.which('node')
    _require(located, 'Missing preinstalled Node')
    path = Path(located).resolve()
    _require(path.is_file() and os.access(path, os.X_OK), 'Physical Node executable required')
    with path.open('rb') as stream:
        _require(stream.read(4) == b'\x7fELF', 'Physical Linux Node required; script shims rejected')
    return path


def _hash(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def _tree(root):
    files = {}
    for path in root.rglob('*'):
        _require(not path.is_symlink() and (path.is_dir() or path.is_file()),
                 'Compiler payload contains a link or special file')
        if path.is_file():
            files[path.relative_to(root).as_posix()] = _hash(path)
    return files


def check_typescript(project, *, _boundary=None):
    """Fresh checks; a private caller may add restrictions via InvocationRejected."""
    try:
        if _boundary is not None:
            _boundary()
        _require(platform.system() == 'Linux', 'Only the Linux native profile is tested')
        root = Path(project).absolute(); inputs = _snapshot(root)
        toolchain = verify_toolchain(); node = _node(); node_sha256 = _hash(node)
        with tempfile.TemporaryDirectory(prefix='dm-ts-check-') as temp:
            base = Path(temp); home = base / 'home'; home.mkdir()
            source = base / 'source'; source.mkdir(); output = base / 'output'; output.mkdir()
            for name, data in inputs.items():
                path = source / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(data)
            env = {'PATH': str(node.parent) + os.pathsep + os.defpath, 'HOME': str(home),
                   'TMPDIR': temp, 'LANG': 'C.UTF-8', 'NODE_DISABLE_COMPILE_CACHE': '1'}
            compiler = driver = payload = driver_sha256 = None

            def unchanged():
                # Caller InvocationRejected retains its original fatal type, including after failure.
                if _boundary is not None:
                    _boundary()
                try:
                    _require(_snapshot(source) == inputs and _snapshot(root) == inputs,
                             'Source inputs changed')
                    _require(not node.is_symlink() and _hash(node) == node_sha256, 'Physical Node changed')
                    verify_toolchain()
                    if payload is not None:
                        _require(all(path.is_dir() and not path.is_symlink() for path in
                                     (compiler, compiler.parent, compiler.parent.parent)),
                                 'Compiler directory changed')
                        _require(_tree(compiler) == payload, 'Verified compiler payload changed')
                    if driver_sha256 is not None:
                        _require(_read(driver) == driver_bytes and _hash(driver) == driver_sha256,
                                 'Private driver changed')
                except (OSError, ValueError, KeyError, TypeError, RecursionError):
                    raise InvocationRejected('TypeScript invocation inputs changed or unavailable') from None

            # This probes an existing system tool, never package code or a downloader.
            with _guarded(unchanged):
                version = run_captured([str(node), '--version'], cwd=base, env=env)
            _require(re.fullmatch(r'v(?:2[0-9]|[3-9][0-9])\.[0-9]+\.[0-9]+', version),
                     'Preinstalled Node >=20 required')
            # Always check fresh graph/age before download, then bytes/archive
            # before script-free offline npm materialization or compiler loading.
            with _guarded(unchanged):
                evidence = install_locked('npm', toolchain, base / 'compiler',
                                          manifest_sha256=MANIFEST_SHA256, lock_sha256=LOCK_SHA256)
            compiler = base / 'compiler/node_modules/typescript'
            payload = _tree(compiler)
            driver_bytes = _read(TOOLING / 'typescript-driver.cjs')
            driver = base / 'driver.cjs'; driver.write_bytes(driver_bytes)
            driver_sha256 = _hash(driver)
            stages = ('format', 'typecheck', 'lint', 'emit')
            for stage in stages:
                with _guarded(unchanged):
                    try:
                        run_captured([str(node), '--no-addons', str(driver), str(compiler / 'lib/typescript.js'),
                                      str(source), str(output), stage, json.dumps(sorted(inputs))], cwd=base, env=env)
                    except NativeProcessRejected:
                        raise CheckRejected('TypeScript check failed: ' + stage) from None
            tests = [str(output / (name[:-3] + '.js')) for name in sorted(inputs) if name.endswith('.test.ts')]
            with _guarded(unchanged):
                try:
                    run_captured([str(node), '--no-addons', '--test', *tests], cwd=output, env=env)
                except NativeProcessRejected:
                    raise CheckRejected('TypeScript check failed: test') from None
            return {'profile': 'linux-standalone-typescript-node16-es2022',
                    'node': {'version': version, 'sha256': node_sha256},
                    'compiler': {'version': '6.0.3', 'entry_sha256': payload['lib/typescript.js'],
                                 'evidence': evidence},
                    'driver_sha256': driver_sha256,
                    'files': {name: hashlib.sha256(data).hexdigest() for name, data in sorted(inputs.items())},
                    'stages': ['format', 'typecheck', 'lint', 'test']}
    except CheckRejected:
        raise
    except (OSError, ValueError, KeyError, TypeError, RecursionError, InstallRejected, NativeProcessRejected):
        raise CheckRejected('TypeScript input/tool/evidence unavailable or rejected') from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--project', type=Path)
    mode.add_argument('--verify-toolchain', action='store_true')
    args = parser.parse_args()
    try:
        if args.project:
            require_clean_review(TOOLING.parent, npm_runtime_caret=True, npm_runtime_peers=True)
            report = check_typescript(args.project)
        else:
            report = {'toolchain_inputs': str(verify_toolchain())}
    except (CheckRejected, ReviewRejected) as error:
        print('BLOCKED: ' + str(error)); return 1
    print(json.dumps(report, sort_keys=True)); return 0


if __name__ == '__main__':
    raise SystemExit(main())
