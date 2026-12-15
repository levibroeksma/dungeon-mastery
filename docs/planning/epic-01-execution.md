# Epic 1 execution record

This record accompanies the bootstrap import. None of the 32 tasks is closed;
creating an issue does not complete its acceptance criteria. The six [GitHub
milestones](https://github.com/levibroeksma/dungeon-mastery/milestones) map to
M01–M06. No due dates, release versions, infrastructure or product scope added.

## Evidence available

- Both the connected GitHub account and the selected Cloud runtime authenticate
  as `levibroeksma` (48326596). Author/committer are repository-local
  `Levi <48326596+levibroeksma@users.noreply.github.com>`; GitHub confirms the email
  is verified. Fetch/push origin is the intended HTTPS repository.
- An expiring integration credential is supplied by the existing environment.
  Installation metadata confirms exactly one selected repository, this project,
  with contents/issues/PR/workflows/actions write and checks/statuses/metadata
  read; no administration grant. No secrets or installation identifiers are
  committed. No global account switch or new credential service.
- 18 local identity/workflow tests pass. A fresh local clone passes the offline
  bootstrap check and the same suite. Real API verification and separate
  read-only GitHub identity workflow runs passed for both initial PR commits.
- The original AGENTS.md instructions are preserved verbatim, with the owner's
  later branch-policy section appended. Public planning copies omit unrelated
  account/setup information. No dependencies installed or features implemented.
- Existing tools used: Git 2.56.1, Python 3.12.14, GitHub CLI 2.46.0 and POSIX
  shell. GitHub-hosted CI provides its own Python/CLI; successful workflow runs
  establish support for its API pagination command. This is an observed
  inventory, not a future toolchain-version decision.

## Human review gate

1. [PR #1](https://github.com/levibroeksma/dungeon-mastery/pull/1) was human-merged.
   The owner then deleted its temporary branch. The stacked
   [PR #2](https://github.com/levibroeksma/dungeon-mastery/pull/2) closed unmerged;
   its bootstrap changes and work branch survive. GitHub rejected retargeting
   that closed PR, so its replacement must target persistent `main` directly.
2. Review and manually merge [replacement PR #35](https://github.com/levibroeksma/dungeon-mastery/pull/35)
   to `main` after its diff and CI checks pass. Do not recreate the deleted identity branch. The old
   retarget-after-merge instructions are withdrawn.
3. Configure and verify automatic work-branch deletion and persistent branch
   protection under [ADR 0001](../adr/0001-persistent-pr-bases.md) before resuming
   regular dependent work. Accept the initial task evidence first.
   The next tasks are backend boundaries (#4), frontend architecture (#5) and
   core documentation templates (#7); then standards (#6) and repository policy
   (#8). Follow the explicit prerequisites below, not milestone numbering alone.

No agent merge or auto-merge is enabled. Until the initial review gate is met,
regular dependent implementation remains open. The bootstrap-preparation part
of M01-01 preceded M01-07; the later bootstrap import/merge is a separate step,
so that identity validation does not depend on a commit it is meant to guard.
All future PR bases are persistent. Dependent implementation waits for the
prerequisite's human merge; it does not create another stacked PR.

## Owner action for repository policy (M01-06)

Reads of branch protection for main/develop returned HTTP 403, `Resource not
accessible by integration`. No rulesets were returned. This does not prove that
branch protection is absent; its configuration remains unverified. Auto-merge
was reported disabled. No protection settings or main/develop refs were changed.

At incident inspection `delete_branch_on_merge` was false. The owner must enable
**Automatically delete head branches** in repository Settings → General and
verify persistent `main`/`develop` deletion protection. This is separate from
auto-merge, which remains disabled. ADR 0001 contains the full setup and
verification checklist. Administrative settings have not been changed by the
agent and are not claimed enforced.

Follow-up after owner configuration: head deletion is now enabled and active
ruleset `protected-branches` covers exactly main/develop, blocks deletion and
force pushes, requires PRs, and has no bypass actors. This is verified through
readable ruleset metadata, separate from legacy branch-protection reads. The
work branch remains unprotected; develop does not yet exist. A later save enabled
the strict up-to-date flag, but its required-check list is empty. The owner must
select Project identity to enforce that named CI check before merge. Recheck
the strict status-check rule and nonempty required-check list after saving;
observe automatic head cleanup on the next ordinary human merge.

With repository-admin access, inspect [branch settings](https://github.com/levibroeksma/dungeon-mastery/settings/branches).
M01-06 must prepare and validate rules requiring PRs and the Project identity
check, preventing direct/force pushes and branch deletion where supported, and
retaining human merges. Apply corresponding develop rules when that branch is
introduced by the approved branching decision. Do not silently mark policy as
technically enforced before a behavioral check.

Review-count choice needs care: agents and owner use the same project account;
GitHub does not allow an author to approve their own PR. Do not blindly require
one self-approval. Document the human review/merge procedure or select an
additional authorized human reviewer before choosing a mandatory review count.
Do not broaden the everyday Cloud credential for administrative setup.

## Task queue

All tasks use specification-driven work and concrete documentation assertions
or Red–Green–Refactor. New direct/transitive packages wait for M04's pre-install
gate. The [approved scope notes](approved-scope-notes.md) take precedence:
basic checks, minimal config, short PR evidence/logs, performance checks around
first sessions, no continuous rules-library WASM gate before the library exists,
and no dashboards, full IaC, permanent staging or product features.

| Task / issue | Priority | Prerequisites | Current status |
| --- | --- | --- | --- |
| [E01-M01-01](https://github.com/levibroeksma/dungeon-mastery/issues/3) | P0 | — | PR #2 closed unmerged; replacement [#35](https://github.com/levibroeksma/dungeon-mastery/pull/35) to main awaits review |
| [E01-M01-02](https://github.com/levibroeksma/dungeon-mastery/issues/4) | P0 | [#3](https://github.com/levibroeksma/dungeon-mastery/issues/3) | Not started; prerequisites first |
| [E01-M01-03](https://github.com/levibroeksma/dungeon-mastery/issues/5) | P0 | [#3](https://github.com/levibroeksma/dungeon-mastery/issues/3) | Not started; prerequisites first |
| [E01-M01-04](https://github.com/levibroeksma/dungeon-mastery/issues/6) | P0 | [#4](https://github.com/levibroeksma/dungeon-mastery/issues/4), [#5](https://github.com/levibroeksma/dungeon-mastery/issues/5) | Not started; prerequisites first |
| [E01-M01-05](https://github.com/levibroeksma/dungeon-mastery/issues/7) | P0 | [#3](https://github.com/levibroeksma/dungeon-mastery/issues/3) | Not started; prerequisites first |
| [E01-M01-06](https://github.com/levibroeksma/dungeon-mastery/issues/8) | P0 | [#3](https://github.com/levibroeksma/dungeon-mastery/issues/3), [#7](https://github.com/levibroeksma/dungeon-mastery/issues/7), [#9](https://github.com/levibroeksma/dungeon-mastery/issues/9) | Not started; admin configuration blocked |
| [E01-M01-07](https://github.com/levibroeksma/dungeon-mastery/issues/9) | P0 | [#3](https://github.com/levibroeksma/dungeon-mastery/issues/3) | Cloud validated; implementation merged in PR #1 |
| [E01-M02-01](https://github.com/levibroeksma/dungeon-mastery/issues/10) | P0 | [#6](https://github.com/levibroeksma/dungeon-mastery/issues/6), [#7](https://github.com/levibroeksma/dungeon-mastery/issues/7), [#9](https://github.com/levibroeksma/dungeon-mastery/issues/9) | Not started; prerequisites first |
| [E01-M02-02](https://github.com/levibroeksma/dungeon-mastery/issues/11) | P0 | [#10](https://github.com/levibroeksma/dungeon-mastery/issues/10), [#20](https://github.com/levibroeksma/dungeon-mastery/issues/20) | Not started; prerequisites first |
| [E01-M02-03](https://github.com/levibroeksma/dungeon-mastery/issues/12) | P0 | [#7](https://github.com/levibroeksma/dungeon-mastery/issues/7), [#10](https://github.com/levibroeksma/dungeon-mastery/issues/10), [#11](https://github.com/levibroeksma/dungeon-mastery/issues/11) | Not started; prerequisites first |
| [E01-M02-04](https://github.com/levibroeksma/dungeon-mastery/issues/13) | P0 | [#11](https://github.com/levibroeksma/dungeon-mastery/issues/11), [#12](https://github.com/levibroeksma/dungeon-mastery/issues/12) | Not started; prerequisites first |
| [E01-M02-05](https://github.com/levibroeksma/dungeon-mastery/issues/14) | P1 | [#8](https://github.com/levibroeksma/dungeon-mastery/issues/8), [#13](https://github.com/levibroeksma/dungeon-mastery/issues/13) | Not started; prerequisites first |
| [E01-M03-01](https://github.com/levibroeksma/dungeon-mastery/issues/15) | P0 | [#6](https://github.com/levibroeksma/dungeon-mastery/issues/6), [#21](https://github.com/levibroeksma/dungeon-mastery/issues/21) | Not started; prerequisites first |
| [E01-M03-02](https://github.com/levibroeksma/dungeon-mastery/issues/16) | P0 | [#4](https://github.com/levibroeksma/dungeon-mastery/issues/4), [#5](https://github.com/levibroeksma/dungeon-mastery/issues/5), [#15](https://github.com/levibroeksma/dungeon-mastery/issues/15) | Not started; prerequisites first |
| [E01-M03-03](https://github.com/levibroeksma/dungeon-mastery/issues/17) | P1 | [#15](https://github.com/levibroeksma/dungeon-mastery/issues/15), [#24](https://github.com/levibroeksma/dungeon-mastery/issues/24) | Not started; prerequisites first |
| [E01-M03-04](https://github.com/levibroeksma/dungeon-mastery/issues/18) | P1 | [#15](https://github.com/levibroeksma/dungeon-mastery/issues/15), [#22](https://github.com/levibroeksma/dungeon-mastery/issues/22), [#25](https://github.com/levibroeksma/dungeon-mastery/issues/25) | Not started; prerequisites first |
| [E01-M03-05](https://github.com/levibroeksma/dungeon-mastery/issues/19) | P1 | [#15](https://github.com/levibroeksma/dungeon-mastery/issues/15), [#25](https://github.com/levibroeksma/dungeon-mastery/issues/25) | Not started; prerequisites first |
| [E01-M04-01](https://github.com/levibroeksma/dungeon-mastery/issues/20) | P0 | [#3](https://github.com/levibroeksma/dungeon-mastery/issues/3), [#6](https://github.com/levibroeksma/dungeon-mastery/issues/6) | Not started; prerequisites first |
| [E01-M04-02](https://github.com/levibroeksma/dungeon-mastery/issues/21) | P0 | [#20](https://github.com/levibroeksma/dungeon-mastery/issues/20) | Not started; prerequisites first |
| [E01-M04-03](https://github.com/levibroeksma/dungeon-mastery/issues/22) | P1 | [#21](https://github.com/levibroeksma/dungeon-mastery/issues/21), [#4](https://github.com/levibroeksma/dungeon-mastery/issues/4) | Not started; prerequisites first |
| [E01-M04-04](https://github.com/levibroeksma/dungeon-mastery/issues/23) | P1 | [#21](https://github.com/levibroeksma/dungeon-mastery/issues/21), [#8](https://github.com/levibroeksma/dungeon-mastery/issues/8) | Not started; prerequisites first |
| [E01-M05-01](https://github.com/levibroeksma/dungeon-mastery/issues/24) | P0 | [#4](https://github.com/levibroeksma/dungeon-mastery/issues/4), [#6](https://github.com/levibroeksma/dungeon-mastery/issues/6) | Not started; prerequisites first |
| [E01-M05-02](https://github.com/levibroeksma/dungeon-mastery/issues/25) | P1 | [#4](https://github.com/levibroeksma/dungeon-mastery/issues/4), [#21](https://github.com/levibroeksma/dungeon-mastery/issues/21), [#24](https://github.com/levibroeksma/dungeon-mastery/issues/24) | Not started; prerequisites first |
| [E01-M05-03](https://github.com/levibroeksma/dungeon-mastery/issues/26) | P1 | [#24](https://github.com/levibroeksma/dungeon-mastery/issues/24), [#25](https://github.com/levibroeksma/dungeon-mastery/issues/25), [#21](https://github.com/levibroeksma/dungeon-mastery/issues/21) | Not started; prerequisites first |
| [E01-M05-04](https://github.com/levibroeksma/dungeon-mastery/issues/27) | P1 | [#24](https://github.com/levibroeksma/dungeon-mastery/issues/24), [#25](https://github.com/levibroeksma/dungeon-mastery/issues/25), [#26](https://github.com/levibroeksma/dungeon-mastery/issues/26) | Not started; prerequisites first |
| [E01-M05-05](https://github.com/levibroeksma/dungeon-mastery/issues/28) | P1 | [#15](https://github.com/levibroeksma/dungeon-mastery/issues/15), [#16](https://github.com/levibroeksma/dungeon-mastery/issues/16), [#21](https://github.com/levibroeksma/dungeon-mastery/issues/21), [#8](https://github.com/levibroeksma/dungeon-mastery/issues/8) | Not started; prerequisites first |
| [E01-M05-06](https://github.com/levibroeksma/dungeon-mastery/issues/29) | P1 | [#26](https://github.com/levibroeksma/dungeon-mastery/issues/26), [#28](https://github.com/levibroeksma/dungeon-mastery/issues/28) | Not started; prerequisites first |
| [E01-M05-07](https://github.com/levibroeksma/dungeon-mastery/issues/30) | P1 | [#27](https://github.com/levibroeksma/dungeon-mastery/issues/27), [#28](https://github.com/levibroeksma/dungeon-mastery/issues/28), [#29](https://github.com/levibroeksma/dungeon-mastery/issues/29), [#23](https://github.com/levibroeksma/dungeon-mastery/issues/23) | Not started; prerequisites first |
| [E01-M06-01](https://github.com/levibroeksma/dungeon-mastery/issues/31) | P1 | [#8](https://github.com/levibroeksma/dungeon-mastery/issues/8), [#12](https://github.com/levibroeksma/dungeon-mastery/issues/12) | Not started; prerequisites first |
| [E01-M06-02](https://github.com/levibroeksma/dungeon-mastery/issues/32) | P1 | [#31](https://github.com/levibroeksma/dungeon-mastery/issues/31), [#28](https://github.com/levibroeksma/dungeon-mastery/issues/28) | Not started; prerequisites first |
| [E01-M06-03](https://github.com/levibroeksma/dungeon-mastery/issues/33) | P1 | [#25](https://github.com/levibroeksma/dungeon-mastery/issues/25), [#31](https://github.com/levibroeksma/dungeon-mastery/issues/31) | Not started; prerequisites first |
| [E01-M06-04](https://github.com/levibroeksma/dungeon-mastery/issues/34) | P1 | [#14](https://github.com/levibroeksma/dungeon-mastery/issues/14), [#17](https://github.com/levibroeksma/dungeon-mastery/issues/17), [#18](https://github.com/levibroeksma/dungeon-mastery/issues/18), [#19](https://github.com/levibroeksma/dungeon-mastery/issues/19), [#23](https://github.com/levibroeksma/dungeon-mastery/issues/23), [#30](https://github.com/levibroeksma/dungeon-mastery/issues/30), [#32](https://github.com/levibroeksma/dungeon-mastery/issues/32), [#33](https://github.com/levibroeksma/dungeon-mastery/issues/33) | Not started; prerequisites first |

The original planning snapshots retain unchecked criteria. The live issues
contain scope, dependencies, acceptance criteria, evidence requirements and
explicit YAGNI overrides. Close only after actual evidence and human acceptance.
