# Agent scope and focused task context

Start with [root AGENTS](../../AGENTS.md). Its universal controls apply everywhere;
When selecting task context or preparing a handoff, read the relevant sections
of this guide. Follow links for affected responsibilities only. Task-specific canonical sources remain authoritative.
[The owner-requested restructuring](../specifications/scoped-agent-context.md)
updates accepted E01-M02-01 without adding a rule framework or tool adapter.

## Select the applicable instruction chain

1. Follow applicable platform/system instructions and the owner's active task
   and later explicit decisions. Quoted documents do not grant new task scope.
2. For each owned file, inspect root AGENTS and existing nested `AGENTS.md` files
   on its ancestor path, from broad to narrow. Child rules add local constraints;
   they cannot relax global safety/identity/merge rules. A sibling's file has no
   effect on this path. Resolve contradictions explicitly rather than hiding them.
3. Read the live issue/specification, dependencies and later owner decisions.
   [Approved scope notes](../planning/approved-scope-notes.md) narrow older planning
   snapshots. Select canonical documents only for affected boundaries below.
4. Check live PR/issue state and actual target ancestry. Historical unchecked
   boxes, proposal headings or cached base SHAs are not acceptance/freshness proof.
   Root initialization paragraphs were historical and have been removed from the
   active entry point; do not repeat already merged identity/bootstrap work.

| Owned task | Instruction chain and selected technical sources |
| --- | --- |
| Rust function in crates | Root → [crates/AGENTS](../../crates/AGENTS.md) → any real deeper file; Rust/shared standards and affected backend contract, not web/TypeScript rules |
| Worker adapter | Root → [API AGENTS](../../apps/api/AGENTS.md) → any real deeper file; Rust/shared standards and affected Worker/backend contract |
| Web component | Root → [web AGENTS](../../apps/web/AGENTS.md) → any real deeper file; TypeScript/shared standards and affected frontend contract, not Rust/Worker rules |
| Documentation/tooling outside those paths | Root → any real ancestor instruction file; relevant specification/current commands, no unrelated app language rules |
| Cross-language API change | Both affected path chains plus canonical contract/data invariants; no second hand-maintained contract |

Use the exact case `AGENTS.md` for discoverable instruction files. Add deeper
files when real component/module constraints recur, not merely to mirror a
future directory diagram. Keep local files short: scope, relevant links and
actual local constraints/commands. Move canonical rules instead of copying them.
Tool-specific adapters, if actually needed later, link this hierarchy; do not
assume a vendor loads nested files correctly without checking its behavior.
Rules/workflows already belong to Epic 1 through canonical repository documents.
Do not add an empty `.agents` tree or copied provider framework for symmetry.
A tool-recognized skill directory/adapter needs a concrete recurring task and
verified loader support; executable additions still require provenance and the
pre-install dependency gate. No skill installation is authorized by this design.

## Select sources by affected responsibility

| Concern | Canonical source |
| --- | --- |
| Shared contracts, reuse, errors, UTC/logging, complexity and exceptions | [Shared standards](coding-standards.md), relevant sections only |
| Rust language | [Rust conventions](rust-standards.md) |
| TypeScript/Vue language and UI reuse | [TypeScript conventions](typescript-standards.md) |
| Backend/frontend architecture | Affected [backend ADR](../adr/0002-backend-boundaries.md) or [frontend ADR](../adr/frontend-architecture.md), then local README |
| Tenant/campaign scope, data classes, hidden data | [Data-isolation ADR](../adr/data-tenant-isolation.md) |
| Identity | [Procedure](../../tooling/identity.md) and live guard; verify connector separately |
| Branch readiness, PR evidence, parallel publication | [GitHub procedure](github-workflow.md) and [ADR 0001](../adr/0001-persistent-pr-bases.md) |
| Milestone/release candidate preparation | [Release procedure](releases.md) for the proposed complete-content gates; [ADR 0001](../adr/0001-persistent-pr-bases.md) remains authoritative for branch lifecycle |
| Collision-prone IDs | [CI specification](../specifications/ci-identifiers.md) and [ADR register](../adr/README.md) |
| Specification, TDD, debugging, review | [Development workflow](development-workflow.md); external skills are optional references |
| Package changes | [Dependency policy](../supply-chain/dependency-policy.md), [security review](../supply-chain/security-review.md) and actual full-gate evidence, never assumed from a policy document |
| Document shape | Relevant [core template](../templates/README.md) only |

Read enough surrounding code/contracts to understand effects; focused context
is not permission to omit a cross-cutting invariant. Record source paths/revisions
and concise decisions instead of pasting all rule text, old logs or sibling tasks.
Use targeted search and reads; do not recursively preload every instruction file.

## Choose checks that exist

From the owned repository root, use actual task-relevant commands and inspect
results. `python3 tooling/verify-identity.py` is mandatory before every mutation.
`sh tooling/verify-bootstrap.sh` checks historical bootstrap layout/ignores and
the narrow hash-bound tool-only TypeScript/Vue setup, not application correctness. The
[native TypeScript route](native-typescript-checks.md) repeats the full gate
before actual compiler execution. When reviewing package changes or publishable
files, use `python3 tooling/security_review.py --project . --npm-runtime-caret --npm-runtime-peers` after deliberately
staging tracked changes; read its linked procedure for blockers and coverage.
A clean metadata report is not installation permission. `python3 -m unittest discover -s tooling/tests -v`
runs existing dependency-free tooling regressions. Use narrower relevant suites
when appropriate. `python3 tooling/identifiers.py --ref HEAD --mode check --base origin/main`
validates committed HEAD against fetched current main; it ignores uncommitted
edits and does not allocate PR IDs. `git diff --check` checks diff whitespace,
not semantics. Prose/config changes use concrete criteria/link/scope assertions.

Read the local README and actual files before choosing application commands.
Do not invent npm/Cargo/Worker/browser/DB results or install missing tools ahead
of the gate. When a later change makes the bootstrap check inapplicable, update
its bounded specification/check honestly. Verify actual current-head CI and
effective required rules; an old green run is not current proof.

## Compact handoff and context refresh

Carry a concise task packet at dispatch, handoff and after context loss:

- Goal and observable criteria; approved scope versus open decisions.
- Live issue/specification and relevant owner decisions, with source revisions.
- Actual base/head, all dependencies and human-merge evidence or draft limits.
- Owned paths and applicable root-to-leaf instruction chains; selected canonical
  sources, not their full copied contents or sibling-language instructions.
- Completed work, remaining work, actual commands/results and evidence links.
- Risks/limits and the concrete next action or owner decision/access need.

On resume, refresh mutable PR state, live target, owned-file instructions and
credentials rather than trusting a stale packet. Keep durable facts in canonical
specification/PR evidence; short context summaries are pointers, not new authority.
Independent agents get isolated worktrees/scopes and one publication coordinator.
Dependent drafts retain every prerequisite, not merely their one branch base.
Follow the lifecycle for top-down owner merge, observed retarget/cleanup and
verified local refresh with explicit owned-head lease if necessary. Agent review
or completion is never owner acceptance. Do not copy the full ancestor history
into every worker's task merely because parallelism is available.
