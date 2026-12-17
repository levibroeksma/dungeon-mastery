"""Empirical qualification of provided npm, using only generated first-party bytes.

This records observed physical tools and mode behavior, not distribution provenance
or permission to execute a candidate package. No registry lookup or source download.
"""
import base64
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import re
import shutil
import sys
import tarfile
import tempfile

from dependency_install import InstallRejected, _materialize, _verify_native_result
from dependency_json import loads as read_json
from dependency_locks import read_npm_lock, require_matching_inputs
from native_process import NativeProcessRejected, run_captured

PROFILE = 'physical-linux-npm-offline-no-scripts-no-bins-v1'
CHECKS = ('fresh-private-home-cache-workspace', 'offline', 'include-root-dev',
          'root-and-dependency-hooks-disabled', 'bin-links-disabled',
          'exact-payload', 'frozen-manifest-lock', 'two-independent-probes')

# Provided-tool source behavior was independently reviewed at immutable npm/cli
# revisions. This is not a source-to-distribution reproducibility attestation.
REVIEWED_SOURCES = {
    '11.19.1': {
        'package.json': 'f6478d5600180a23f73e4217610c7709a71cedb4ae13f6c3e15ecb457f5d4fd6',
        'lib/commands/ci.js': 'fb9ed5eb26d841dfcdf8cffaa3c33be3edda6ee27797b5db5ccbfbaba86e4315',
        'node_modules/@npmcli/arborist/lib/arborist/rebuild.js': '31cff57da873a9b2ce1fd16fbb6ce7d68108ce2bae628ca43b5772ab5ee5336c',
    },
    '10.9.9': {
        'package.json': '7c04bf69824d17a1db64defd3a9a86d538781bf2d6ca2764e3f1143fa5b71166',
        'lib/commands/ci.js': '76cacc0ed9bbee8a7c1e5d5656201403a4dd688d31ee141b531c9e85a7e75e9e',
        'node_modules/@npmcli/arborist/lib/arborist/rebuild.js': '7c84a15c1946e9b32774c930a3241e55ad9e2a5b77d5864c2b753235a665ac5e',
    },
}


class QualificationRejected(ValueError):
    """Provided tool identity or observed fixed behavior could not be established."""


def _require(condition):
    if not condition:
        raise QualificationRejected('Provided npm mode qualification rejected')


def _sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def _reviewed_source(root, version):
    _require(version in REVIEWED_SOURCES)
    _require(all((root / name).is_file() and not (root / name).is_symlink()
                 and _sha(root / name) == expected
                 for name, expected in REVIEWED_SOURCES[version].items()))


def _supported_node(npm_version, node_version):
    parts = tuple(map(int, node_version.removeprefix('v').split('.')))
    major, minor, _ = parts
    if npm_version == '11.19.1':
        return (major == 20 and minor >= 17) or parts >= (22, 9, 0)
    if npm_version == '10.9.9':
        return (major == 18 and minor >= 17) or parts >= (20, 5, 0)
    return False


def _tree_sha(root):
    # Bind loaded npm code and bundled dependencies, not merely its tiny launcher.
    digest = hashlib.sha256()
    for path in sorted(root.rglob('*')):
        _require(not path.is_symlink() and (path.is_dir() or path.is_file()))
        if path.is_file():
            digest.update(path.relative_to(root).as_posix().encode() + b'\0')
            digest.update(bytes.fromhex(_sha(path)))
    return digest.hexdigest()


def _identities():
    """Inspect before invoking: a Corepack/downloader shell is never accepted."""
    _require(platform.system() == 'Linux')
    paths = [shutil.which(name) for name in ('npm', 'node')]
    _require(all(paths))
    npm, node = (Path(path).resolve(strict=True) for path in paths)
    _require(npm.name == 'npm-cli.js' and npm.parent.name == 'bin'
             and npm.is_file() and node.is_file() and os.access(node, os.X_OK))
    with node.open('rb') as stream:
        _require(stream.read(4) == b'\x7fELF')
    # This reviewed launcher shape excludes shell shims and manager downloaders.
    _require(npm.read_bytes() == b"#!/usr/bin/env node\nrequire('../lib/cli.js')(process)\n")
    root = npm.parent.parent
    package = read_json((root / 'package.json').read_bytes())
    _require(package.get('name') == 'npm' and isinstance(package.get('version'), str)
             and re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', package['version'])
             and (root / 'lib/cli.js').is_file())
    _reviewed_source(root, package['version'])
    with tempfile.TemporaryDirectory(prefix='dm-node-identity-') as directory:
        private = Path(directory)
        node_version = run_captured([str(node), '--version'], cwd=private,
                                   env={'PATH': os.defpath, 'HOME': directory,
                                        'TMPDIR': directory, 'LANG': 'C.UTF-8'},
                                   timeout=15, max_output_bytes=1024)
    _require(re.fullmatch(r'v[0-9]+\.[0-9]+\.[0-9]+', node_version))
    _require(_supported_node(package['version'], node_version))
    return ({'path': str(npm), 'sha256': _sha(npm), 'version': package['version'],
             'source_tree_sha256': _tree_sha(root)},
            {'path': str(node), 'sha256': _sha(node), 'version': node_version})


def _fixture():
    """Invented inert identifiers; these bytes never come from a public package."""
    name = 'dm-firstparty-npm-qualification'
    sentinel = 'node -e "require(\'fs\').writeFileSync(process.env.HOME+\'/HOOK_EXECUTED\',\'bad\')"'
    hooks = {key: sentinel for key in ('preinstall', 'install', 'postinstall',
                                     'prepublish', 'preprepare', 'prepare', 'postprepare')}
    dependency = {'name': name, 'version': '1.0.0', 'scripts': hooks,
                  'bin': {'dm-qualification-bin': 'bin.js'}}
    files = {'package.json': json.dumps(dependency, sort_keys=True).encode(),
             'payload.txt': b'Generated first-party qualification payload.\n',
             'bin.js': b"#!/usr/bin/env node\nrequire('fs').writeFileSync(process.env.HOME+'/BIN_EXECUTED','bad')\n"}
    body = io.BytesIO()
    with tarfile.open(fileobj=body, mode='w:gz') as archive:
        for name_in_package, content in sorted(files.items()):
            info = tarfile.TarInfo('package/' + name_in_package)
            info.size = len(content)
            info.mode = 0o755 if name_in_package == 'bin.js' else 0o644
            archive.addfile(info, io.BytesIO(content))
    payload = body.getvalue()
    integrity = 'sha512-' + base64.b64encode(hashlib.sha512(payload).digest()).decode()
    manifest = {'name': 'dm-firstparty-qualification-root', 'version': '1.0.0',
                'scripts': hooks, 'devDependencies': {name: '1.0.0'}}
    lock = {'name': manifest['name'], 'version': '1.0.0', 'lockfileVersion': 3,
            'requires': True, 'packages': {'': manifest, 'node_modules/' + name: {
                'version': '1.0.0', 'dev': True, 'hasInstallScript': True,
                'resolved': 'https://registry.npmjs.org/' + name + '/-/' + name + '-1.0.0.tgz',
                'integrity': integrity, 'bin': dependency['bin']}}}
    manifest_bytes, lock_bytes = (json.dumps(value, sort_keys=True).encode() for value in (manifest, lock))
    inventory = read_npm_lock(manifest_bytes, lock_bytes)
    return manifest_bytes, lock_bytes, inventory, [(inventory.records[0], payload, files, None)]


def _probe(npm, node):
    manifest, lock, inventory, packages = _fixture()
    with tempfile.TemporaryDirectory(prefix='dm-npm-qualification-') as directory:
        stage = Path(directory)
        work, version = _materialize('npm', stage, packages, manifest, lock,
                                     npm_command=(node['path'], npm['path']))
        require_matching_inputs(inventory, (work / 'package.json').read_bytes(),
                                (work / 'package-lock.json').read_bytes())
        _verify_native_result('npm', work, packages, inventory)
        _require(not any((stage / 'home' / name).exists()
                         for name in ('HOOK_EXECUTED', 'BIN_EXECUTED')))
        _require(not (work / 'node_modules/.bin').exists())
        _require(version == npm['version'])
        return version


def verify_npm_qualification(report):
    """Recheck current physical identity; never treats saved JSON as authority.

    Callers must obtain the report by calling qualify_npm_mode themselves at the
    live boundary. This identity guard alone does not repeat empirical probes.
    """
    try:
        _require(type(report) is dict and report.get('profile') == PROFILE
                 and type(report.get('probes')) is int and report['probes'] == 2
                 and report.get('checks') == CHECKS)
        npm, node = _identities()
        _require(report.get('npm') == npm and report.get('node') == node)
    except QualificationRejected:
        raise
    except (OSError, ValueError, TypeError, KeyError, NativeProcessRejected):
        raise QualificationRejected('Provided npm identity unavailable or changed') from None


def qualify_npm_mode():
    """Two independent fresh fixed-mode probes against provided physical tools."""
    try:
        npm, node = _identities()
        for _ in range(2):
            _probe(npm, node)
            _require(_identities() == (npm, node))
        report = {'profile': PROFILE, 'npm': npm, 'node': node, 'probes': 2, 'checks': CHECKS}
        verify_npm_qualification(report)
        return report
    except QualificationRejected:
        raise
    except (OSError, ValueError, TypeError, KeyError, NativeProcessRejected):
        raise QualificationRejected('Provided npm mode qualification failed') from None


if __name__ == '__main__':
    try:
        print(json.dumps(qualify_npm_mode(), sort_keys=True))
    except QualificationRejected as error:
        print('BLOCKED: ' + str(error), file=sys.stderr)
        raise SystemExit(1)
