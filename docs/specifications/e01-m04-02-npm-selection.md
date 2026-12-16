# npm root and installed-package development selection

Status: Implemented correction; owner review/merge pending. Follow-up to #21
and prerequisite work for TypeScript in [#15](https://github.com/levibroeksma/dungeon-mastery/issues/15).
Base main `723afd6a`; both #66/#67 are owner-merged. No real package/tool install.
Decision: [npm selection ADR](../adr/npm-development-selection.md).

## Required behavior

| Criterion | Condition | Observable result |
| --- | --- | --- |
| SELECT-1 | Root normal/dev graph selected for the fixed npm mode | Both groups require exact pins; root manifest/lock agree; every selected direct/transitive version receives existing age/origin/edge/byte checks |
| SELECT-2 | Installed lock entry, registry version or archive contains its own devDependencies | Ignore publisher-only edges consistently at all three positions; keep declaration-object/string shape validation and existing metadata/lock JSON rejection |
| SELECT-3 | Publisher dev contains a range/URL or conflicts with a runtime pin | It adds no selected node and cannot override selected runtime requirements; it gains no approval/download/execution right |
| SELECT-4 | Missing/young/mismatched root dev or runtime child, root range, or orphan lock entry | Reject before installer/cache seeding; local invalidity precedes registry lookup; no partial permit |
| SELECT-5 | Fresh offline native npm fixture, caller NODE_ENV=production | Explicit --include=dev installs the root tool and its runtime child twice from verified archives; publisher tools remain absent, hooks do not run, inputs unchanged |
| SELECT-6 | Unsupported semantics or unavailable evidence | Retain peer/workspace/bundle/optional/platform/source restrictions and existing response limits; no install-first fallback |

## Evidence and bounds

The graph/registry positive case failed before the selection correction. After
those layers passed, the actual native fixture still failed at archive comparison;
archive selection and fixed native mode were then corrected. Tests use synthetic
metadata and tarballs only; actual npm exercises the production install function.
CI runs both the boundary suite and this native case. Record commands/results and
independent review in the PR; preserve the full #15 acceptance gap.

At this selection slice, the 2 MiB metadata cap was unchanged. For the later
per-origin proposal, see the [metadata budget amendment](e01-m04-02-npm-metadata-budget.md). A metadata-only TypeScript packument request
was blocked by it; a GET-header observation reported 16,068,406 bytes without
reading that body. This establishes a separate transport limitation, not permission
to raise the bound, trust abbreviated metadata, install a compiler or infer age.
No TypeScript or other external artifact was downloaded/installed. Only synthetic
fixture packages were materialized; their package code was not executed.

No dependency approval is inferred from ignoring an unselected field. Cargo and
materialization-only execution restrictions remain unchanged. No product, new
tool/skill, infrastructure, deployment, migration, flag or cost is introduced.
New ADR ID remains pending for main CI, with no shared index edits.
