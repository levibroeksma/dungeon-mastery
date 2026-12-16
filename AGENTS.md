# Dungeon Mastery — agent instructions

## Bootstrap status

This is the initial repository commit for Dungeon Mastery. The owner has authorized this one-time initialization from the verified GitHub connection. The project is not yet ready for feature development.

The next task is E01-M01-07 (project-specific GitHub identity and credential management). Validate the Codex cloud runtime and local project identity before further commits, pushes or project mutations. Obtain the prepared bootstrap and approved roadmap from the owner's handoff. Do not invent missing requirements.

## Repository and identity

- Repository: `levibroeksma/dungeon-mastery`.
- Use only the GitHub identity `levibroeksma` for project commits and GitHub actions. Verify the effective authenticated actor, commit author and committer, and intended remote separately. Stop on any mismatch or missing verification.
- Prefer isolated project credentials. If desktop account switching is necessary, restore the owner-configured default account on exit, including failure or cancellation. Never expose tokens or private configuration in the repository or logs.
- The owner alone reviews and merges PRs. Do not merge autonomously. The one-time initial commit is not permission to push directly to protected branches during normal development.

## Development principles

- Specification-driven and test-driven development. Red–Green–Refactor; never weaken tests to hide defects. For configuration and documentation, use concrete assertions.
- Separation of concerns, SOLID, KISS, YAGNI, pragmatic DRY and the rule of three for equivalent UI components. Keep security and business-rule invariants centralized.
- Hexagonal Rust backend, domain-oriented Vue 3 frontend with strict TypeScript, PostgreSQL, Cloudflare Workers; validate provider adapters in Epic 1. Do not install dependencies until the dependency gate is ready: trusted registry, actual package/version existence, at least 48 hours since publication, including transitive dependencies.
- Small scoped PRs, independent review, human merge, and separate issues for unrelated findings. No unapproved infrastructure or costs. Use local development, protected deployed development and production; no separate permanent staging environment.
- Do not publish private planning material or credentials. Review the supplied bootstrap for public-repository suitability before committing it.

Follow the approved roadmap and task dependencies. Do not start product implementation before the relevant foundation is complete.

## Approved branch lifecycle decision — 2026-12-15

E01-M01-07's Cloud identity guard was merged in PR #1. Revalidate identity before
every mutation; use the current execution record for remaining task status.

- PR bases must be persistent: `main` during bootstrap, `develop` for normal work
  once introduced and protected, and `main` for accepted releases. Never target a
  temporary work branch or create stacked PR bases.
- Dependent implementation waits for its prerequisite's human merge, then starts
  from the updated persistent base. Check the base, prerequisite and scoped diff
  before opening each PR.
- Enable automatic deletion of merged work branches. Preserve and protect `main`
  and `develop` against deletion, including when `develop` is a release PR head.
- Automatic cleanup does not permit automatic merging. Owner review/merge remains
  mandatory. Settings require owner verification; do not claim they are applied.
- Work branches must be up to date with their persistent target before merge,
  with required checks passing. Enforce strict required status checks; rebase
  using the verified project identity when needed, never force-push `main` or
  `develop`, and verify settings rather than inferring them from documentation.

See [ADR 0001](docs/adr/0001-persistent-pr-bases.md) for the approved decision,
owner configuration, verification and recovery from closed PR #2.
Use the [GitHub contribution procedure](docs/contributing/github-workflow.md)
for task/PR templates, readiness checks, labels, milestones and review evidence.

## GitHub-generated base integration verification

Ordinary work commits and authenticated project operations retain the exact
levibroeksma identity policy. The CI correction on this branch proposes a
constrained platform-committer exception, effective on main only after human
review/merge: GitHub-signed base integrations still require the exact project
author, verified web-flow account/committer and signature attestation, two merge
parents and proof of the incoming parent's persistent-base ancestry in this
same-repository owner PR. Missing proof or another identity blocks the check.
See [ADR 0004](docs/adr/0004-verified-github-base-integrations.md). Local credential
guards, ordinary committers, strict freshness and owner-only PR merge remain.

## Owner decision — collision-prone identifiers

New locally allocated IDs that can collide across parallel branches remain
pending until CI assigns them from merged integration history. This applies to
ADRs and any future namespace with the same risk. Use stable descriptive source
paths/references; do not reserve sequential numbers or edit shared indexes in
parallel PRs. Preserve published IDs/links. A future namespace needs a specified,
tested CI allocator/check before assigning final IDs; implement only actual needs.
External/provider IDs and existing approved roadmap IDs are not local counters.
See [CI identifiers](docs/specifications/ci-identifiers.md) and the
[ADR register](docs/adr/README.md) for the read-only catalogue and pending format.
CI does not commit to protected branches or merge PRs.

## Coding standards and data invariants

Use [coding standards](docs/contributing/coding-standards.md) as the single
conventions source for Rust/strict TypeScript, boundaries, errors, logging,
UTC clocks, reuse, complexity review and documented exceptions. Data classes,
server-verified tenant/campaign scope and negative access cases are defined in
the [data-isolation ADR](docs/adr/data-tenant-isolation.md). Follow the linked
specification; do not infer runtime enforcement from documentation assertions.

## Agent scope and independent parallel work

Use the [instruction guide](docs/contributing/agent-instructions.md) to resolve
current task context, applicable canonical rules and checks. Earlier bootstrap
paragraphs are historical after the owner's merges; verify the live issue/PR
state and ancestry rather than repeating completed initialization. The guard
still runs before every project mutation, with no credential/account fallback.

The owner permits independent subagents to work in parallel: assign isolated
worktrees/branches and nonoverlapping owned scopes, with a named publication
coordinator. Independent PRs target main during foundation. The owner's latest dependent-PR
decision below supersedes the older no-stacking/wait-for-implementation clauses;
another agent's result is never owner acceptance. Shared Git/account settings
and mutations require coordination. No agent merges or enables auto-merge.
Follow the guide's task-context example; tool-specific adapters, if needed later,
link canonical rules instead of copying or weakening them.

## Latest owner override — dependent PR branches

The owner now permits dependent implementation before prerequisite merge, with
the child PR based on the real prerequisite work branch. This explicitly
supersedes the earlier appended requirements that every PR base be persistent,
that work branches never be bases, and that dependent implementation wait for
human merge. Independent PRs keep their persistent base; human-only merge and
all credential/security checks remain unchanged.

Follow [the dependent-PR lifecycle](docs/contributing/github-workflow.md#dependent-pr-lifecycle)
and [ADR 0001](docs/adr/0001-persistent-pr-bases.md): record parent/revision/root,
keep children draft pending top-down parent human merge, then verify actual
retarget/cleanup, current persistent tip, scoped diff and real CI before readiness.
Never merge a child into a work-parent branch. Do not assume deleting any branch
retargets safely; use the documented observed recovery if it does not.
