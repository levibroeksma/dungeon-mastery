# ADR 0001 — Persistent PR bases and automatic work-branch deletion

Status: accepted and configured by the owner on 2026-12-15. Automatic head
deletion, persistent-branch protection, strict freshness and the required CI
check are verified. PR #35's human merge also demonstrated work-head cleanup.

## Context

PR #2 targeted the temporary identity branch used by PR #1. The owner merged
PR #1 and deleted that branch; GitHub closed PR #2 without merging it. This
made ordinary branch cleanup break the next review. Manual retargeting at just
the right moment is not an acceptable prerequisite for merging a PR.

The owner requires merged work branches to be deleted automatically. GitHub
already closes a PR when it is merged; branches are deleted rather than closed.

## Decision

| Change | PR base | Head branch lifecycle |
| --- | --- | --- |
| Current bootstrap/foundation setup | `main` | Short-lived work branch; delete after human merge |
| Normal work once `develop` exists and is protected | `develop` | Short-lived work branch; delete after human merge |
| Accepted release from development | `main` | `develop` persists; protect against deletion |

- `main` and the future `develop` are persistent integration branches. Do not
  create `develop` or change the default branch solely to repair this incident.
- PRs must never target a temporary work branch. No stacked PR bases, even for
  documentation or a small dependency. Independent PRs may share a persistent
  base; dependent implementation waits for its prerequisite's human merge.
- Start the next dependent branch from the updated persistent base. Before
  opening a PR, verify its base exists, is `main` or the approved `develop`,
  contains the prerequisite, and its diff contains only the intended change.
- The owner alone reviews and merges. Keep auto-merge disabled. Automatic
  branch deletion runs after that human merge; it does not authorize merging.
- A PR branch must be up to date with its persistent target before merge, and
  required checks must pass on the updated branch. Enforce this using strict
  required status checks in the persistent-branch ruleset.
- GitHub's automatic deletion setting concerns merged PR heads. Closing an
  unmerged PR does not merge its work or request deletion of that work branch.

## Owner configuration

1. Open [repository Settings → General](https://github.com/levibroeksma/dungeon-mastery/settings).
   In **Pull Requests**, enable **Automatically delete head branches**.
   Its API setting is `delete_branch_on_merge: true`.
2. Keep **Allow auto-merge** disabled (`allow_auto_merge: false`). No merge-method
   change or custom cleanup workflow is needed for this decision.
3. Open [Settings → Rules → Rulesets](https://github.com/levibroeksma/dungeon-mastery/settings/rules).
   Create or edit an **Active branch ruleset** targeting `main` and `develop`.
   Enable **Restrict deletions**, without an agent bypass. It may target the
   future `develop` name before that branch exists. Existing equivalent branch
   protection can be retained; verify its effective deletion protection.
4. Keep routine work branches outside deletion restrictions that would prevent
   GitHub from deleting merged heads. Do not apply a blanket deletion restriction
   to every branch. A protected persistent release head such as `develop` must
   remain after its PR to `main` is merged.
5. In that ruleset, enable **Require status checks to pass**. Add the existing
   **Project identity** check (GitHub Actions as its expected source if offered).
   Enable **Require branches to be up to date before merging** and save.
   The API representation is a `required_status_checks` rule with
   `parameters.strict_required_status_checks_policy: true` and a nonempty
   `required_status_checks` list containing the actual check context.
   Add further checks only once they exist; do not require nonexistent checks.

When the target advances, update the work branch against its live persistent
target ref and rerun required checks. Do not use the cached PR base SHA as proof
that it includes the current target. The original exact-committer predicate
rejected even valid GitHub-signed updates; [ADR 0004](0004-verified-github-base-integrations.md)
proposes verifying those constrained base integrations separately, effective
after human merge of the correction. Verified-identity rebases remain available.
If rewriting an owned work branch is necessary, verify its remote head and use
an explicit force-with-lease. Never force-push a persistent integration branch.

Required PR/check protections remain part of E01-M01-06. Do not choose an
impossible required self-approval: owner and agent use the same project account.
Do not broaden ordinary Cloud credentials to apply administrative settings.

## Verification and current limitation

At incident inspection, read-only API evidence showed:

- `default_branch: main`;
- `delete_branch_on_merge: false` (owner action outstanding);
- `allow_auto_merge: false`;
- PR #1 merged; its temporary head is absent;
- PR #2 closed and unmerged; its head branch and commits still exist.

The routine Cloud credential lacks administration access; branch-protection
reads previously returned HTTP 403. Do not claim deletion protection is active
without evidence. These were legacy branch-protection reads, distinct from
readable public ruleset endpoints. After settings are saved, verify the repository
flag, inspect active protection for persistent branches, then observe the next
ordinary human merge: its PR closes, work head disappears, integration base
persists, and no other PR closes because it targeted that head. Do not create
throwaway merges or delete a protected branch merely to test these settings.

### Follow-up validation of the owner's saved ruleset

Read-only inspection of ruleset `protected-branches` (29597283) confirms:

- Enforcement is `active`; target is `branch`.
- Includes exactly `refs/heads/main` and `refs/heads/develop`, no exclusions.
- Rules include `deletion`, `non_fast_forward` and `pull_request`.
- No bypass actors; current actor's bypass permission is `never`.
- Required approval count is zero, avoiding impossible self-approval while
  retaining the required PR and the owner's human review/merge procedure.
- Repository `delete_branch_on_merge` is now true; auto-merge remains false.
- `main` is reported protected; the work head is unprotected; `develop` does not
  yet exist. Its name is already covered by the saved ruleset.
- The saved `required_status_checks` rule has
  `strict_required_status_checks_policy: true` and a nonempty check list:
  `context: Project identity`, `integration_id: 15368` (GitHub Actions).
  The effective rules for `main` contain the same strict rule and named check.
  This supersedes the earlier partial save with an empty required-check list.

The saved configuration validates deletion/force-push/PR/check protection without
destructive testing. The owner merged PR #35 into `main` as commit
`1694e7e1033d7b3bce90d52a526ebaacefe4234e`. Its work head
`foundation/e01-m01-01-bootstrap` is absent, `main` remains protected, and no other
work heads remain. This is post-merge cleanup evidence; no throwaway merge or
destructive protection test was used. No administrative setting was changed by
the agent. This follow-up supersedes the earlier incomplete observations.

## Recovery and consequences

GitHub rejected retargeting closed PR #2 with HTTP 422: "Cannot change the base
branch of a closed pull request." Preserve that PR as incident history and
open a replacement bootstrap PR from the surviving head to `main`. Review its
diff and rerun checks. Do not recreate the deleted identity branch just to keep
the old stacked arrangement alive. No lost work and no autonomous merge.
The bootstrap was human-reviewed and merged in
[replacement PR #35](https://github.com/levibroeksma/dungeon-mastery/pull/35) to `main`;
its temporary head was then automatically deleted.

This favors a short review dependency queue over stacked reviews. The tradeoff
is waiting for prerequisite merges; cleanup no longer needs coordinated manual
retargeting. The approved `work → develop → main` release direction is retained.
No additional integration branches, services, paid tooling or deployment added.

Related tasks: E01-M01-06 (#8), E01-M06-01 (#31), bootstrap E01-M01-01 (#3).
This decision supersedes the earlier PR #2 retarget-after-merge instructions.
