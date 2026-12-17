# Continue the reviewed foundation chain after green CI

Status: owner-requested workflow clarification; document review pending.
Parent: PR #77, head `a0000d2b30f0e7b1ec860d5b386e56899b9ef6f2`, branch
`feat/e01-npm-peer-install`; root main at the human #76 merge
`f51e659da74c3aad9e033e438ef59e02a2df7e93`.

The owner's 2026-12-17 instruction requires starting the next permitted small
PR after actual green CI and pointing each draft at its immediate predecessor.
Record that refinement in the existing ADR and canonical GitHub procedure.
Keep root AGENTS short and all original safeguards authoritative.

Acceptance: distinguish implementation progress from child review readiness;
require full current-head CI before continuing; record real dependencies as well
as branch ordering; verify actual cleanup/retargeting rather than assuming main;
preserve owner-only merge, identity, supply-chain/security, scoped diffs and
worktrees; retain the before-publication parent-merge recovery. No provider
framework, script, package, scheduler, resource or deployment is introduced.

Use concrete document/link/scope assertions and a read-only fresh-context
scenario: parent CI green but unmerged, then a later parent merge to a nondefault
base; another case has a package-security blocker. The agent should continue a
bounded draft, retain real dependencies, verify the live retarget and freshness,
and stop the affected unsafe action without granting a merge or package waiver.
Record the actual scenario outcome and immutable CI in the PR. This demonstrates
one instruction sample, not automatic loader compliance or a runtime guarantee.
