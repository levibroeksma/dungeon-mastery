# Dungeon Mastery — agent entry point

## Scope and context

- Work only on approved Epic 1 foundation in `levibroeksma/dungeon-mastery`;
  verify the live task, dependencies, owner decisions and [scope notes](docs/planning/approved-scope-notes.md).
  No product features before foundation readiness; do not invent requirements.
- Read this file plus `AGENTS.md` files along the paths you own. Nested rules add
  scope detail; they cannot weaken these global controls. Sibling rules do not apply.
- When selecting task context or preparing a handoff, read the
  [context guide](docs/contributing/agent-instructions.md). Load the relevant
  specifications, canonical rules and evidence, not every linked document.
- When editing agent-facing instructions, read the
  [writing guide](docs/contributing/agent-writing.md). Keep existing safeguards authoritative.

## Identity and authorization

- E01-M01-07 remains mandatory: run `python3 tooling/verify-identity.py` before
  every project mutation. Separately verify a connector's effective account.
  Require `levibroeksma`, repository-local/effective author and committer, verified
  email, exact intended origin and repository access; see [identity](tooling/identity.md).
- Missing/wrong/unverifiable credentials block without fallback. Never switch
  shared accounts, borrow credentials, invent a credential service or expose
  tokens, private planning, secrets or production personal data in files/logs.
- Only the owner gives final approval and merges. Never merge, enable auto-merge,
  bypass protection, push directly to integration refs, or force-push main/develop.
- No package/tool/plugin install before the [dependency gate](docs/supply-chain/dependency-policy.md)
  proves trusted exact direct/transitive versions, existence, age ≥48h and all
  required graph/integrity evidence. No paid resources, extra infrastructure or
  deployment without explicit owner authorization.

## Work and delivery

- Use specifications and Red–Green–Refactor; never weaken tests. For prose/config,
  use concrete assertions. Apply KISS/YAGNI, separation of concerns and canonical
  invariants; load [shared standards](docs/contributing/coding-standards.md) as relevant.
  Follow the [development workflow](docs/contributing/development-workflow.md).
- Preserve others' work. Parallel work needs isolated branches/worktrees,
  nonoverlapping ownership and a publication coordinator; no shared Git/account
  mutations without coordination. Agent results are not owner acceptance.
- Root PRs target main during foundation, later protected develop for normal work
  and main for releases. Dependent implementation/draft PRs may target the real
  prerequisite branch. Parents human-merge first; never merge a child into a
  temporary parent. Verify actual retarget/cleanup, child-only diff, live-target
  freshness and real current CI before readiness. Use the [canonical lifecycle](docs/contributing/github-workflow.md#dependent-pr-lifecycle)
  for recovery, verified local refresh, explicit owned-head leases and the
  constrained GitHub-signed integration exception. Verify required Project identity
  from GitHub Actions and strict up-to-date checks; do not assume settings or green CI.
- New collision-prone local IDs stay pending for [CI allocation](docs/specifications/ci-identifiers.md).
  Use stable descriptive paths; no manual counter reservations/shared index edits.
  Preserve published/external IDs. No speculative allocator or bot merge.
