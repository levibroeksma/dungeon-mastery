"""Review publishable working-tree bytes and exact locked package metadata."""
import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile

from dependency_advisories import fetch_advisories
from dependency_graph import inspect_npm_edges, inspect_cargo_edges
from dependency_registry import fetch_npm_execution_review, npm_execution_capabilities
from dependency_json import loads as read_json
from dependency_metadata import validate_check_clock
from native_process import run_captured
from npm_qualification import qualify_npm_mode, verify_npm_qualification
import vue_hook_disposition as hook_policy

MAX_FILES = 2048
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_TOTAL_BYTES = 32 * 1024 * 1024
MAX_FINDINGS = 256
MAX_PACKAGES = 128
SECRET_RULES = (
    ('github-token', re.compile(rb'\bgh[pousr]_[A-Za-z0-9]{36,255}\b')),
    ('github-fine-grained-token', re.compile(rb'\bgithub_pat_[A-Za-z0-9_]{80,255}\b')),
    ('aws-access-identifier', re.compile(rb'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b')),
    ('private-key-header', re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----')),
)


class ReviewRejected(ValueError):
    """Incomplete evidence or findings cannot authorize later execution."""


def _require(condition, message):
    if not condition:
        raise ReviewRejected(message)


def _git(root, *arguments):
    tool = shutil.which('git')
    _require(tool, 'Preinstalled Git required')
    with tempfile.TemporaryDirectory(prefix='dm-review-git-') as home:
        env = {'PATH': os.defpath, 'HOME': home, 'LANG': 'C.UTF-8',
               'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull}
        return run_captured([str(Path(tool).resolve()), '-c', 'core.fsmonitor=false', *arguments],
                            cwd=root, env=env, strip_output=False)


def _snapshot(root):
    _require(root.is_dir() and not root.is_symlink(), 'Regular Git root required')
    _require(Path(_git(root, 'rev-parse', '--show-toplevel').removesuffix('\n')).resolve() == root,
             'Review must start at the Git root')
    names = _git(root, 'ls-files', '--cached', '--others', '--exclude-standard', '-z').split('\0')
    _require(names[-1] == '', 'Incomplete Git candidate list')
    names = set(names[:-1]); _require(len(names) <= MAX_FILES, 'Too many candidate files')
    object_format = _git(root, 'rev-parse', '--show-object-format').removesuffix('\n')
    _require(object_format in ('sha1', 'sha256'), 'Unsupported Git object format')
    indexed = {}
    for record in _git(root, 'ls-files', '--stage', '-z').split('\0')[:-1]:
        header, name = record.split('\t', 1)
        mode, identifier, stage = header.split(' ')
        _require(mode in ('100644', '100755') and stage == '0' and name not in indexed
                 and re.fullmatch('[0-9a-f]{' + str(hashlib.new(object_format).digest_size * 2) + '}', identifier),
                 'Unmerged, linked or unsupported Git index entry')
        indexed[name] = identifier
    _require(indexed.keys() <= names, 'Incomplete Git candidate inventory')
    inputs, total = {}, 0
    for name in sorted(names):
        relative = Path(name)
        _require(not relative.is_absolute() and all(p not in ('', '.', '..', '.git') for p in name.split('/')),
                 'Invalid candidate path')
        path = root / relative
        _require(not any(p.is_symlink() for p in (path, *path.parents)) and path.is_file(),
                 'Candidate link, submodule, special or missing file rejected')
        with path.open('rb') as stream:
            data = stream.read(MAX_FILE_BYTES + 1)
        total += len(data)
        _require(len(data) <= MAX_FILE_BYTES and total <= MAX_TOTAL_BYTES, 'Candidate byte limit exceeded')
        if name in indexed:
            blob = b'blob ' + str(len(data)).encode() + b'\0' + data
            _require(hashlib.new(object_format, blob).hexdigest() == indexed[name],
                     'Git index differs from working tree; review and stage intended bytes first')
        inputs[name] = data
    return inputs


def _secrets(inputs):
    findings = []
    for name, body in sorted(inputs.items()):
        name_bytes = name.encode()
        hidden_name = any(pattern.search(name_bytes) for _, pattern in SECRET_RULES)
        location = ({'path': '[redacted-name]', 'path_sha256': hashlib.sha256(name_bytes).hexdigest()}
                    if hidden_name else {'path': name})
        for rule, pattern in SECRET_RULES:
            if pattern.search(name_bytes):
                findings.append({'kind': 'secret', 'rule': rule, **location, 'line': 0})
            for match in pattern.finditer(body):
                findings.append({'kind': 'secret', 'rule': rule, **location,
                                 'line': body.count(b'\n', 0, match.start()) + 1})
                _require(len(findings) <= MAX_FINDINGS, 'Too many security findings')
            _require(len(findings) <= MAX_FINDINGS, 'Too many security findings')
    return findings


def _packages(inputs, *, npm_runtime_caret=False, npm_runtime_peers=False):
    candidates, root_findings, contexts = set(), [], {}
    profile = _npm_profile(npm_runtime_caret, npm_runtime_peers)
    pairs = (('package.json', 'package-lock.json', 'npm', inspect_npm_edges),
             ('Cargo.toml', 'Cargo.lock', 'cargo', inspect_cargo_edges))
    for manifest, lock, ecosystem, inspect in pairs:
        folders = {str(Path(name).parent) for name in inputs if Path(name).name in (manifest, lock)}
        for folder in folders:
            names = [str(Path(folder) / name) for name in (manifest, lock)]
            _require(all(name in inputs for name in names), 'Incomplete manifest/lock pair')
            bodies = tuple(inputs[name] for name in names)
            graph = (inspect(*bodies, runtime_caret=npm_runtime_caret, runtime_peers=npm_runtime_peers) if ecosystem == 'npm'
                     else inspect(*bodies))
            if ecosystem == 'npm':
                capabilities = npm_execution_capabilities(read_json(inputs[names[0]]))
                if capabilities['install_hooks'] or capabilities['gypfile']:
                    root_findings.append({'kind': 'root-install-capability', 'path': names[0],
                                          'hooks': capabilities['install_hooks'], 'gypfile': capabilities['gypfile']})
                inventory = graph.inventory
                if folder == hook_policy.ROOT and (
                        inventory.manifest_sha256 != hook_policy.MANIFEST_SHA256
                        or inventory.lock_sha256 != hook_policy.LOCK_SHA256 or profile != hook_policy.PROFILE):
                    root_findings.append({'kind': 'disposition-context-drift', 'path': folder})
                for row in inventory.records:
                    contexts.setdefault((ecosystem, row.package, row.version), []).append(
                        hook_policy.PackageContext(folder, inventory.manifest_sha256,
                            inventory.lock_sha256, profile, row.location, row.source, row.declared_integrity))
            candidates.update((ecosystem, row.package, row.version) for row in graph.inventory.records)
    _require(len(candidates) <= MAX_PACKAGES, 'Too many selected package versions')
    return sorted(candidates), root_findings, contexts


def _npm_profile(caret, peers):
    return 'stable-runtime-caret-peers-v1' if peers else 'stable-runtime-caret-v1' if caret else 'exact-v1'


def review_project(project, *, npm_runtime_caret=False, npm_runtime_peers=False):
    """Fresh source review; scoped npm qualification uses first-party fixtures only."""
    try:
        _require(type(npm_runtime_caret) is bool and type(npm_runtime_peers) is bool
                 and (not npm_runtime_peers or npm_runtime_caret), 'Explicit npm requirement profile required')
        started = validate_check_clock(datetime.now(timezone.utc))
        root = Path(project).absolute(); inputs = _snapshot(root)
        findings = _secrets(inputs); packages, pending, dispositions = [], [], []
        # Do not transmit a candidate token embedded in malformed package metadata.
        local_findings = bool(findings)
        if not local_findings:
            candidates, roots, contexts = _packages(inputs, npm_runtime_caret=npm_runtime_caret, npm_runtime_peers=npm_runtime_peers)
            findings.extend(roots); local_findings = bool(roots)
            if local_findings: candidates = []
            for ecosystem, package, version in candidates:
                known_rule = ecosystem == 'npm' and (package, version) in hook_policy.RULES
                capabilities = ((fetch_npm_execution_review(package, version, include_bindings=True) if known_rule
                                 else fetch_npm_execution_review(package, version)) if ecosystem == 'npm'
                                else {'execution_review': 'archive-and-source-required-before-build'})
                advisories = fetch_advisories(ecosystem, package, version)
                packages.append({'ecosystem': ecosystem, 'package': package, 'version': version,
                                 'execution': capabilities, 'advisories': advisories})
                findings.extend({'kind': 'advisory', 'ecosystem': ecosystem, 'package': package,
                                 'version': version, **finding} for finding in advisories['findings'])
                original = None
                if capabilities.get('install_hooks') or capabilities.get('gypfile'):
                    original = {'kind': 'install-capability', 'ecosystem': ecosystem,
                                'package': package, 'version': version,
                                'hooks': capabilities['install_hooks'], 'gypfile': capabilities['gypfile']}
                selected = contexts.get((ecosystem, package, version), [])
                proposed = hook_policy.disposition(package, version, selected, capabilities, started) if known_rule else None
                # Disappearing declarations are drift, not a hook-free replacement of the approved bytes.
                if known_rule and any(c.path == hook_policy.ROOT for c in selected) and proposed is None and original is None:
                    original = {'kind': 'disposition-binding-drift', 'ecosystem': ecosystem,
                                'package': package, 'version': version}
                if proposed is not None:
                    pending.append((package, version, selected, capabilities, original))
                elif original is not None:
                    findings.append(original)
                _require(len(findings) + len(pending) <= MAX_FINDINGS, 'Too many security findings')
        # Do not run even disposable native probes when any other finding blocks.
        qualification = None
        if pending and not findings:
            qualification = qualify_npm_mode()
            verify_npm_qualification(qualification)
        _require(_snapshot(root) == inputs, 'Candidate files changed during security review')
        inventory = hashlib.sha256()
        for name, body in sorted(inputs.items()):
            inventory.update(name.encode() + b'\0' + hashlib.sha256(body).digest())
        finished = validate_check_clock(datetime.now(timezone.utc))
        _require(finished >= started, 'Security review clock moved backward')
        still_eligible = qualification is not None and not findings and all(
            hook_policy.disposition(package, version, selected, capabilities, finished) is not None
            for package, version, selected, capabilities, original in pending)
        for package, version, selected, capabilities, original in pending:
            if still_eligible:
                dispositions.append({'finding': original,
                    'disposition': hook_policy.disposition(package, version, selected, capabilities, finished),
                    'contexts': [asdict(context) for context in selected], 'qualification': qualification})
            else:
                findings.append(original)
        _require(len(findings) + len(dispositions) <= MAX_FINDINGS, 'Too many security findings')
        return {'profile': 'working-tree-known-shapes-exact-lock-advisories',
                'checked_at': finished.isoformat(),
                'inventory_sha256': inventory.hexdigest(), 'files': len(inputs),
                'npm_requirement_profile': _npm_profile(npm_runtime_caret, npm_runtime_peers),
                'dependency_review': 'not-run-local-findings' if local_findings else 'complete',
                'packages': packages, 'findings': findings, 'finding_dispositions': dispositions}
    except ReviewRejected:
        raise
    except (OSError, ValueError, KeyError, TypeError, RecursionError, OverflowError):
        raise ReviewRejected('Security review evidence unavailable or rejected') from None


def require_clean_review(project, *, npm_runtime_caret=False, npm_runtime_peers=False):
    report = review_project(project, npm_runtime_caret=npm_runtime_caret, npm_runtime_peers=npm_runtime_peers)
    _require(not report['findings'], 'Security findings block execution; use the review CLI for fixed identifiers')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--npm-runtime-caret', action='store_true')
    parser.add_argument('--npm-runtime-peers', action='store_true')
    args = parser.parse_args()
    try:
        report = review_project(args.project, npm_runtime_caret=args.npm_runtime_caret, npm_runtime_peers=args.npm_runtime_peers)
    except ReviewRejected as error:
        print(json.dumps({'outcome': 'blocked', 'reason': str(error)})); return 1
    print(json.dumps(report, sort_keys=True))
    return int(bool(report['findings']))


if __name__ == '__main__':
    raise SystemExit(main())
