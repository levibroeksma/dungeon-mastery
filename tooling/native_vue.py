"""Fresh-gated bounded Vue SFC checks, plus separate first-party pure TS tests."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import tempfile

from dependency_metadata import validate_check_clock
from native_process import NativeProcessRejected, run_captured
from vue_hook_disposition import APPROVED_AT, EXPIRES_AT
from native_typescript import (_node, _tree, _hash, _read, check_typescript,
                               CheckRejected as TypeScriptRejected, InvocationRejected as TypeScriptInvocationRejected)
from vue_typecheck_toolchain import materialize

TOOLING = Path(__file__).resolve().parent
MAX_FILES = 128
MAX_BYTES = 8 * 1024 * 1024


class CheckRejected(ValueError):
    """Fixed safe diagnostic; native output never leaves this boundary."""


def _require(condition, message):
    if not condition:
        raise CheckRejected(message)


class _InvocationRejected(CheckRejected, TypeScriptInvocationRejected):
    """Fatal integrity/authorization failure across Vue and delegated TS checks."""


class _ApprovalRejected(_InvocationRejected):
    """Fatal invocation failure, never an expected negative fixture result."""


def _approval_clock():
    previous = None

    def check():
        nonlocal previous
        try:
            now = validate_check_clock(datetime.now(timezone.utc))
        except (ValueError, TypeError, OverflowError):
            raise _ApprovalRejected('Vue approval expired or unavailable') from None
        if not APPROVED_AT <= now < EXPIRES_AT:
            raise _ApprovalRejected('Vue approval expired or unavailable')
        if previous is not None and now < previous:
            raise _ApprovalRejected('Vue approval clock moved backward')
        previous = now

    return check


def _snapshot(root):
    _require(root.is_dir() and not root.is_symlink(), 'Regular source directory required')
    inputs = {}
    for path in root.rglob('*'):
        relative = path.relative_to(root)
        _require(not path.is_symlink(), 'Linked source rejected')
        _require(re.fullmatch(r'[A-Za-z0-9_./-]+', relative.as_posix()) and
                 not any(part.startswith('.') for part in relative.parts), 'Unsupported source path')
        if path.is_dir():
            continue
        _require(path.suffix in ('.ts', '.vue') and not path.name.endswith('.d.ts'),
                 'Only Vue/TypeScript source supported; no config/packages/assets')
        _require(not (relative.parts[0] == 'logic' and path.suffix != '.ts'),
                 'Logic subtree contains only standalone TypeScript')
        _require(not path.name.endswith('.test.ts') or relative.parts[0] == 'logic',
                 'Executable tests belong in separate logic subtree')
        data = _read(path); data.decode('utf-8', errors='strict')
        inputs[relative.as_posix()] = data
        _require(len(inputs) <= MAX_FILES, 'Too many input files')
    _require(sum(map(len, inputs.values())) <= MAX_BYTES, 'Source snapshot exceeds limit')
    _require(any(name.endswith('.vue') for name in inputs), 'At least one Vue SFC required')
    _require(any(name.startswith('logic/') and name.endswith('.test.ts') for name in inputs),
             'At least one separate pure logic test required')
    return inputs


def check_vue(project):
    """Materialize anew on every call; never run Vue or its application imports.

    This is a checking routine for reviewed first-party sources, not a sandbox.
    Only the explicitly separate dependency-free logic/ subtree executes tests.
    """
    try:
        approval = _approval_clock(); approval()
        _require(platform.system() == 'Linux', 'Only Linux native profile supported')
        root = Path(project).absolute(); inputs = _snapshot(root); node = _node(); node_sha256 = _hash(node)
        with tempfile.TemporaryDirectory(prefix='dm-vue-check-') as temp:
            base = Path(temp); home = base / 'home'; home.mkdir()
            env = {'PATH': str(node.parent) + os.pathsep + os.defpath, 'HOME': str(home),
                   'TMPDIR': temp, 'LANG': 'C.UTF-8', 'NODE_DISABLE_COMPILE_CACHE': '1'}
            version = run_captured([str(node), '--version'], cwd=base, env=env)
            _require(re.fullmatch(r'v(?:2[0-9]|[3-9][0-9])\.[0-9]+\.[0-9]+', version),
                     'Preinstalled Node >=20 required')
            workspace = base / 'compiler'
            approval(); evidence = materialize(workspace); approval()
            modules = workspace / 'node_modules'
            payload = _tree(modules)
            required = ('typescript/lib/typescript.js', 'typescript/lib/tsc.js', 'vue-tsc/index.js',
                        '@vue/compiler-sfc/dist/compiler-sfc.cjs.js', '@vue/compiler-dom/dist/compiler-dom.cjs.js')
            _require(all(name in payload for name in required), 'Verified compiler entry unavailable')
            return _check_in_workspace(root, inputs, node, node_sha256, version, base, workspace, evidence, payload, env, approval)

    except CheckRejected:
        raise
    except (OSError, ValueError, KeyError, TypeError, RecursionError, NativeProcessRejected):
        raise CheckRejected('Vue input/tool/evidence unavailable or rejected') from None


def _check_in_workspace(root, inputs, node, node_sha256, version, base, workspace, evidence, payload, env, approval):
    modules = workspace / 'node_modules'
    required = ('typescript/lib/typescript.js', 'typescript/lib/tsc.js', 'vue-tsc/index.js',
                '@vue/compiler-sfc/dist/compiler-sfc.cjs.js', '@vue/compiler-dom/dist/compiler-dom.cjs.js')
    _require(all(name in payload for name in required), 'Verified compiler entry unavailable')
    source = Path(tempfile.mkdtemp(prefix='source-', dir=workspace))
    for name, data in inputs.items():
        path = source / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(data)
    config = workspace / (source.name + '.json')
    config_bytes = (json.dumps({'compilerOptions': {
        'target': 'ES2022', 'module': 'ESNext', 'moduleResolution': 'Bundler',
        'strict': True, 'noEmit': True, 'types': [], 'lib': ['ES2022', 'DOM', 'DOM.Iterable'],
        'skipLibCheck': False, 'noUnusedLocals': True, 'noUnusedParameters': True,
        'noImplicitReturns': True, 'noFallthroughCasesInSwitch': True,
        'allowImportingTsExtensions': True},
        'vueCompilerOptions': {'strictTemplates': True},
        'files': [source.name + '/' + name for name in sorted(inputs)]}, sort_keys=True) + '\n').encode()
    config.write_bytes(config_bytes)
    driver_bytes = _read(TOOLING / 'vue-driver.cjs')
    driver = base / 'driver.cjs'; driver.write_bytes(driver_bytes)

    def unchanged():
        approval()
        try:
            _require(_hash(node) == node_sha256, 'Physical Node changed during checks')
            _require(_snapshot(root) == inputs and _snapshot(source) == inputs,
                     'Source inputs changed during checks')
            _require(_tree(modules) == payload, 'Verified compiler payload changed')
            _require(config.read_bytes() == config_bytes and driver.read_bytes() == driver_bytes,
                     'Check configuration or driver changed')
        except CheckRejected as error:
            raise _InvocationRejected(str(error)) from None
        except (OSError, ValueError, KeyError, TypeError, RecursionError):
            raise _InvocationRejected('Vue invocation inputs changed or unavailable') from None

    for stage in ('format', 'lint', 'typecheck'):
        unchanged()
        try:
            run_captured([str(node), '--no-addons', str(driver), str(modules), str(source),
                          str(config), stage, json.dumps(sorted(inputs))], cwd=workspace, env=env)
        except NativeProcessRejected:
            unchanged()
            raise CheckRejected('Vue check failed: ' + stage) from None
        unchanged()
    unchanged()
    try:
        logic = check_typescript(source / 'logic', _boundary=unchanged)
    except TypeScriptInvocationRejected:
        unchanged()
        raise _InvocationRejected('Delegated TypeScript invocation rejected') from None
    except TypeScriptRejected:
        unchanged()
        raise CheckRejected('Vue check failed: logic-test') from None
    unchanged()
    return {'profile': 'linux-bounded-vue-sfc-strict',
            'node': {'version': version, 'sha256': node_sha256},
            'compiler': {'vue-tsc': '3.4.1', 'vue': '3.5.47', 'typescript': '6.0.3',
                         'evidence': evidence, 'payload_sha256': hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest(),
                         'entries': {name: payload[name] for name in required}},
            'driver_sha256': hashlib.sha256(driver_bytes).hexdigest(),
            'files': {name: hashlib.sha256(data).hexdigest() for name, data in sorted(inputs.items())},
            'stages': ['format', 'lint', 'typecheck', 'logic-test'], 'logic': logic}


def _qualify_projects(projects):
    """One fresh fixed-graph invocation for a closed first-party fixture batch only.

    All snapshots precede materialization. No caller-supplied evidence or compiler
    path is accepted; this helper is not the public per-project checking route.
    """
    approval = _approval_clock(); approval()
    snapshots = [(Path(project).absolute(), _snapshot(Path(project).absolute())) for project in projects]
    _require(platform.system() == 'Linux', 'Only Linux native profile supported')
    node = _node(); node_sha256 = _hash(node)
    with tempfile.TemporaryDirectory(prefix='dm-vue-qualification-') as temp:
        base = Path(temp); home = base / 'home'; home.mkdir()
        env = {'PATH': str(node.parent) + os.pathsep + os.defpath, 'HOME': str(home),
               'TMPDIR': temp, 'LANG': 'C.UTF-8', 'NODE_DISABLE_COMPILE_CACHE': '1'}
        version = run_captured([str(node), '--version'], cwd=base, env=env)
        _require(re.fullmatch(r'v(?:2[0-9]|[3-9][0-9])\.[0-9]+\.[0-9]+', version),
                 'Preinstalled Node >=20 required')
        workspace = base / 'compiler'
        approval(); evidence = materialize(workspace); approval()
        payload = _tree(workspace / 'node_modules')
        results = []
        for root, inputs in snapshots:
            approval()
            try:
                result = _check_in_workspace(root, inputs, node, node_sha256, version, base, workspace, evidence, payload, env, approval)
            except (TypeScriptInvocationRejected, _InvocationRejected):
                raise
            except CheckRejected as error:
                result = error
            _require(_tree(workspace / 'node_modules') == payload, 'Compiler changed during qualification')
            _require(all(_snapshot(original) == selected for original, selected in snapshots),
                     'Fixture batch changed during qualification')
            approval(); results.append(result)
        return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    args = parser.parse_args()
    try:
        report = check_vue(args.project)
    except CheckRejected as error:
        print('BLOCKED: ' + str(error)); return 1
    print(json.dumps(report, sort_keys=True)); return 0


if __name__ == '__main__':
    raise SystemExit(main())
