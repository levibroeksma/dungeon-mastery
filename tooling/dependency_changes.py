"""Compare immutable declared dependency graphs; never installation or build approval."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path, PurePosixPath
import re

from dependency_graph import inspect_npm_edges, inspect_cargo_edges
from dependency_locks import MAX_INPUT_BYTES
from security_review import _git

PAIRS = (('npm', 'package.json', 'package-lock.json'), ('cargo', 'Cargo.toml', 'Cargo.lock'))
NAMES = {name for _, *names in PAIRS for name in names}


class ChangesRejected(ValueError):
    """Incomplete, unsupported or unavailable immutable input."""


def _require(condition):
    if not condition:
        raise ChangesRejected('Dependency revision/input unsupported or incomplete')


def _inventory(inputs):
    _require(isinstance(inputs, dict) and len(inputs) <= 2048)
    result = {}
    for ecosystem, manifest, lock in PAIRS:
        folders = {str(PurePosixPath(name).parent) for name in inputs
                   if PurePosixPath(name).name in (manifest, lock)}
        for folder in sorted(folders):
            prefix = '' if folder == '.' else folder + '/'
            _require(prefix + manifest in inputs and prefix + lock in inputs)
            m, l = inputs[prefix + manifest], inputs[prefix + lock]
            graph = (inspect_npm_edges(m, l, runtime_caret=True, runtime_peers=True)
                     if ecosystem == 'npm' else inspect_cargo_edges(m, l))
            root = '' if ecosystem == 'npm' else graph.root
            rows = []
            for entry in graph.inventory.records:
                node = entry.location if ecosystem == 'npm' else (entry.package, entry.version)
                parents = [parent for parent, child in graph.edges if child == node]
                row = asdict(entry)
                row['roles'] = ([ 'direct' ] if root in parents else []) + (
                    ['transitive'] if any(parent != root for parent in parents) else [])
                rows.append(row)
            result[(folder, ecosystem)] = {
                'manifest_sha256': graph.inventory.manifest_sha256,
                'lock_sha256': graph.inventory.lock_sha256,
                'packages': rows, 'edges': graph.edges,
                'peer_edges': getattr(graph, 'peer_edges', ()),
                'declarations': getattr(graph, 'declarations', ()),
                'peer_declarations': getattr(graph, 'peer_declarations', ()),
            }
    return result


def compare_inputs(base, head):
    """Pure bounded declared-input diff. All profiles still need fresh registry/byte proof."""
    try:
        before, after = _inventory(base), _inventory(head)
        changes = []
        for folder, ecosystem in sorted(before.keys() | after.keys()):
            left, right = before.get((folder, ecosystem)), after.get((folder, ecosystem))
            if left == right: continue
            old = left['packages'] if left else []
            new = right['packages'] if right else []
            changes.append({'path': folder, 'ecosystem': ecosystem,
                            'before': left, 'after': right,
                            'removed': [row for row in old if row not in new],
                            'added': [row for row in new if row not in old]})
        workers = sorted(name for name in head if name == 'apps/api/Cargo.toml'
                         or name.startswith('apps/api/') and name.endswith('/Cargo.toml'))
        return {'scope': 'declared-graphs-only-not-install-or-build-approval',
                'changes': changes,
                'worker': {'status': 'blocked-build-profile-required' if workers else
                           'not-applicable-no-worker-manifest', 'manifests': workers}}
    except ChangesRejected:
        raise
    except (ValueError, TypeError, KeyError, RecursionError):
        raise ChangesRejected('Dependency graph unsupported or incomplete') from None


def _read_revision(project, revision):
    # Full object IDs only: no ref movement, option injection, revision expressions or fallback.
    _require(isinstance(revision, str) and re.fullmatch(r'(?:[0-9a-f]{40}|[0-9a-f]{64})', revision))
    _require(_git(project, '--no-replace-objects', 'cat-file', '-t', revision).strip() == 'commit')
    listing = _git(project, '--no-replace-objects', 'ls-tree', '-rz', '--full-tree', revision).split('\0')
    _require(listing[-1] == '' and len(listing) <= 2049)
    inputs = {}; total = 0
    for record in listing[:-1]:
        header, name = record.split('\t', 1)
        mode, kind, oid = header.split(' ')
        _require(mode in ('100644', '100755') and kind == 'blob')
        _require(all(part not in ('', '.', '..', '.git') for part in name.split('/'))
                 and not name.startswith('/') and not any(ord(c) < 32 for c in name))
        if PurePosixPath(name).name not in NAMES: continue
        _require(int(_git(project, '--no-replace-objects', 'cat-file', '-s', oid)) <= MAX_INPUT_BYTES)
        body = _git(project, '--no-replace-objects', 'cat-file', 'blob', oid).encode('utf-8')
        total += len(body); _require(total <= 8 * MAX_INPUT_BYTES)
        inputs[name] = body
    return inputs


def compare_revisions(project, base, head):
    """Read only Git commit blobs, never working files, checkout, resolver or network."""
    try:
        root = Path(project).absolute()
        report = compare_inputs(_read_revision(root, base), _read_revision(root, head))
        return {'base': base, 'head': head, **report}
    except ChangesRejected:
        raise
    except (OSError, ValueError, TypeError):
        raise ChangesRejected('Immutable dependency revisions unavailable or rejected') from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--base', required=True)
    parser.add_argument('--head', required=True)
    args = parser.parse_args()
    try:
        report = compare_revisions(args.project, args.base, args.head)
        print(json.dumps(report, indent=2, sort_keys=True))
        return int(report['worker']['status'] == 'blocked-build-profile-required')
    except ChangesRejected as error:
        print('BLOCKED: ' + str(error)); return 1


if __name__ == '__main__': raise SystemExit(main())
