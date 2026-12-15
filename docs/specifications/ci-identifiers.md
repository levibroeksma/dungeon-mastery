# CI-assigned identifiers

Owner decision: new identifiers that could clash across parallel branches remain
pending until CI assigns them from merged integration history. This applies to
ADRs and any future identifier namespace with the same risk. GitHub issue/PR IDs,
external account IDs and already approved roadmap task IDs are not locally
allocated counters. Existing published identifiers and links remain stable.

## Observed regression

PR #40 and merged #39 used distinct ADR numbers, 0003 and 0002. The conflict was
in their shared hand-edited ADR register, including reservation/status text for
0004. Reserving different numbers did not prevent that shared-file conflict.

## Acceptance criteria

1. New ADRs use a stable descriptive filename and `ADR pending` / `ID: pending`.
   No hand-assigned number or per-PR edit of the shared register. Links use paths.
2. PR CI checks pending documents and preserves existing assignments; it does
   not allocate final IDs. After human merge into main, CI derives the catalogue
   from first-parent integration history, in merge order. Multiple ADRs in one
   merge sort by path. Reruns and out-of-order workflow completion give the same
   assignment for an immutable revision. No reservation state or CI writer race.
3. Legacy ADRs 0001, 0002, 0004 and their paths are retained. The next ID is 0005;
   historical gaps are not reused. Assigned documents cannot be renamed/deleted;
   supersede them explicitly. A later source edit cannot replace an assigned ID.
4. CI publishes the authoritative catalogue for its immutable revision in its
   run log and job summary. Source files keep stable pending placeholders; CI
   never renames them or writes commits/PRs/refs. Main's latest successful push
   run is the current catalogue; older runs remain revision-specific evidence.
5. Missing/shallow history, duplicate legacy IDs, manual numbering of new ADRs,
   malformed pending records, missing assigned documents and stale PR ancestry
   fail closed. No package install, third-party Action or new service is needed.
6. Document the general rule in AGENTS, contribution/template guidance and a
   pending ADR. A future namespace needs its own proven CI allocation/check
   before a final ID is introduced; do not prebuild unused registry abstractions.

## Verification

Use synthetic Git repositories to test parallel merges in both orders, reruns,
multiple records, legacy gaps, rejected manual IDs/renames/deletions and malformed
or incomplete history. Exercise the CLI and PR/push modes. Keep Project identity,
strict freshness, read-only permissions and owner-only merges unchanged. The new
ID registry check is additional CI; it is not claimed required in the ruleset
until the owner selects it after a real run exists.
