#!/usr/bin/env python3
"""Read-only ADR catalogue derived from first-parent integration history."""
import argparse
from pathlib import Path
import re
import subprocess
import sys

BASELINE = 'f2343de5bbb06598d22ada5126ff4f67027814a1'
LEGACY = re.compile(r'docs/adr/([0-9]{4})-[a-z0-9-]+\.md\Z')
PENDING = re.compile(r'docs/adr/[a-z][a-z0-9]*(?:-[a-z0-9]+)*\.md\Z')


class Invalid(Exception):
    pass


def require(value, message):
    if not value:
        raise Invalid(message)


class History:
    def __init__(self, repository):
        self.repository = repository

    def git(self, *args):
        result = subprocess.run(['git', '-C', self.repository, *args],
                                capture_output=True, text=True, timeout=60)
        require(result.returncode == 0, 'Git history unavailable')
        return result.stdout.strip()

    def revision(self, ref):
        return self.git('rev-parse', '--verify', '--end-of-options', ref + '^{commit}')

    def snapshot(self, ref):
        records = {}
        paths = self.git('ls-tree', '-r', '--name-only', ref, '--', 'docs/adr').splitlines()
        for path in paths:
            if path == 'docs/adr/README.md':
                continue
            require(path.endswith('.md'), 'Unexpected ADR source: ' + path)
            # A tree entry must be an ordinary file, never a symlink/submodule.
            mode = self.git('ls-tree', ref, '--', path).split()[0]
            require(mode == '100644', 'ADR must be an ordinary Markdown file')
            body = self.git('show', ref + ':' + path)
            first = body.splitlines()[0] if body else ''
            legacy = LEGACY.fullmatch(path)
            if legacy:
                number = int(legacy[1])
                require(number > 0 and first.startswith(f'# ADR {number:04d} — '),
                        'Legacy filename/header ID mismatch')
                records[path] = number
            else:
                require(PENDING.fullmatch(path) and first.startswith('# ADR pending — ')
                        and '\nID: pending\n' in '\n' + body + '\n',
                        'New ADR requires stable slug, ADR pending and ID: pending')
                records[path] = None
        return records

    def catalogue(self, baseline, ref):
        require(self.git('rev-parse', '--is-shallow-repository') == 'false',
                'Complete integration history required')
        baseline, ref = self.revision(baseline), self.revision(ref)
        chain = self.git('rev-list', '--first-parent', '--reverse', ref).splitlines()
        require(baseline in chain, 'Baseline missing from first-parent integration history')
        legacy = self.snapshot(baseline)
        require(legacy and all(n is not None for n in legacy.values()),
                'Baseline must contain only legacy numbered ADRs')
        require(len(set(legacy.values())) == len(legacy), 'Duplicate legacy ID')
        assigned = dict(legacy)
        next_id = max(assigned.values()) + 1
        for revision in chain[chain.index(baseline) + 1:]:
            current = self.snapshot(revision)
            self.validate(current, assigned, legacy)
            for path in sorted(current.keys() - assigned.keys()):
                assigned[path] = next_id
                next_id += 1
        return assigned, legacy, ref

    @staticmethod
    def validate(current, assigned, legacy):
        require(assigned.keys() <= current.keys(), 'Assigned ADR removed or renamed')
        for path, number in current.items():
            if number is not None:
                require(legacy.get(path) == number, 'New/manual numbered ADR forbidden')
            else:
                require(path not in legacy, 'Legacy ID cannot become pending')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', default='.')
    parser.add_argument('--baseline', default=BASELINE)
    parser.add_argument('--ref', required=True)
    parser.add_argument('--mode', choices=['check', 'publish'], required=True)
    parser.add_argument('--base')
    args = parser.parse_args()
    try:
        history = History(args.repository)
        ref = history.revision(args.ref)
        if args.mode == 'check':
            require(args.base, 'PR check requires current integration base')
            assigned, legacy, base = history.catalogue(args.baseline, args.base)
            require(history.git('merge-base', ref, base) == base, 'PR is behind current base')
            current = history.snapshot(ref)
            history.validate(current, assigned, legacy)
            catalogue = {path: assigned.get(path) for path in current}
        else:
            catalogue, _, _ = history.catalogue(args.baseline, ref)
        rows = ['# ID registry — ADR', '', f'Revision: `{ref}`. Mode: {args.mode}.', '',
                'PR additions remain pending; only merged main CI publishes final IDs.', '',
                '| ID | Stable document path |', '| --- | --- |']
        for path, number in sorted(catalogue.items(), key=lambda item: (item[1] is None, item[1] or 0, item[0])):
            label = f'{number:04d}' if number is not None else 'pending'
            rows.append(f'| {label} | `{path}` |')
        print('\n'.join(rows))
    except (Invalid, OSError, subprocess.TimeoutExpired) as error:
        # Never forward raw Git/process output (which may include credentials).
        print('BLOCKED: ' + (str(error) if isinstance(error, Invalid)
                            else 'Identifier history unavailable'), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
