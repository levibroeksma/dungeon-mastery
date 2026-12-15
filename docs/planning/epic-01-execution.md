# Epic 1 execution record

The bootstrap and selected Cloud identity path are accepted after human merges
of PR #1 and #35 (issues #9 and #3). Core documentation templates are accepted
after human-merged PR #37 (issue #7). The other 29 tasks remain open; creating
an issue does not complete its acceptance criteria. The six [GitHub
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

## Completed bootstrap gate and next work

1. PR #1's identity guard and PR #35's recovered bootstrap were human-merged.
   PR #2 remains closed incident history. The replacement targeted persistent
   main; its temporary head was deleted after merge.
2. The owner enabled automatic work-head deletion and configured active
   protected-branches for exactly main/develop, with no bypass actors. Effective
   main rules require PRs, Project identity from GitHub Actions and strict
   up-to-date branches. Deletion and force pushes are blocked on the integration
   refs. Auto-merge remains off; develop does not yet exist.
3. PR #37 completed the core documentation templates (#7). Backend boundaries
   (#4) and frontend architecture (#5) remain eligible independent tasks. The
   repository-policy implementation (#8) is prepared for review in the current
   task; its prerequisite templates are now accepted. Standards (#6) still
   waits for #4/#5's human merges. All task PRs target current main directly.

All PR bases remain persistent. Dependent implementation waits for prerequisite
human merges. The bootstrap-preparation part of M01-01 preceded M01-07; the later
bootstrap import/merge was a separate step, avoiding a credential-gate cycle.
No product feature or package installation is authorized by finishing this gate.

## Repository policy evidence (M01-06)

[ADR 0001](../adr/0001-persistent-pr-bases.md) records the approved policy and
configuration procedure. Latest verified repository state:

| Setting | Evidence |
| --- | --- |
| Default branch | main |
| Automatic deletion of merged heads | delete_branch_on_merge=true |
| Automatic merging | allow_auto_merge=false |
| protected-branches | active; exactly main/develop; no exclusions or bypass actors |
| Persistent branch rules | deletion, non_fast_forward, pull_request |
| Required check | Project identity; GitHub Actions integration 15368 |
| Up-to-date requirement | strict_required_status_checks_policy=true |
| Effective main rules | same required check, strict flag, PR and deletion/force-push rules |
| Human merge | PR #35, commit 1694e7e1033d7b3bce90d52a526ebaacefe4234e |
| Cleanup | bootstrap work head absent after merge; main remains protected |

Legacy branch-protection reads initially returned HTTP 403; public ruleset
metadata subsequently provided the effective evidence above. The owner applied
the settings; the agent did not broaden credentials or perform admin mutations.
No destructive protection test was performed. Strict CI configuration is
verified; deliberate stale/failed-PR merge attempts were not needed or made.

E01-M01-06 remains open pending human review/merge of its templates and
contribution procedure. Its acceptance evidence is recorded in
[the task specification](../specifications/e01-m01-06.md). GitHub does not allow author self-approval; configured approval count
is zero and the owner retains human review and the final merge action. This
setup does not prove a separate person's approval and does not permit agent
merges. Develop protection is configured by name and must be rechecked when
that branch is introduced. Later quality checks are added only once they exist.

## Task queue

All tasks use specification-driven work and concrete documentation assertions
or Red–Green–Refactor. New direct/transitive packages wait for M04's pre-install
gate. The [approved scope notes](approved-scope-notes.md) take precedence:
basic checks, minimal config, short PR evidence/logs, performance checks around
first sessions, no continuous rules-library WASM gate before the library exists,
and no dashboards, full IaC, permanent staging or product features.

| Task / issue | Priority | Prerequisites | Current status |
| --- | --- | --- | --- |
| [E01-M01-01](https://github.com/levibroeksma/dungeon-mastery/issues/3) | P0 | — | Accepted; human-merged in [#35](https://github.com/levibroeksma/dungeon-mastery/pull/35) |
| [E01-M01-02](https://github.com/levibroeksma/dungeon-mastery/issues/4) | P0 | [#3](https://github.com/levibroeksma/dungeon-mastery/issues/3) | Not started; prerequisites first |
| [E01-M01-03](https://github.com/levibroeksma/dungeon-mastery/issues/5) | P0 | [#3](https://github.com/levibroeksma/dungeon-mastery/issues/3) | Not started; prerequisites first |
| [E01-M01-04](https://github.com/levibroeksma/dungeon-mastery/issues/6) | P0 | [#4](https://github.com/levibroeksma/dungeon-mastery/issues/4), [#5](https://github.com/levibroeksma/dungeon-mastery/issues/5) | Not started; prerequisites first |
| [E01-M01-05](https://github.com/levibroeksma/dungeon-mastery/issues/7) | P0 | [#3](https://github.com/levibroeksma/dungeon-mastery/issues/3) | Accepted; human-merged in PR #37 |
| [E01-M01-06](https://github.com/levibroeksma/dungeon-mastery/issues/8) | P0 | [#3](https://github.com/levibroeksma/dungeon-mastery/issues/3), [#7](https://github.com/levibroeksma/dungeon-mastery/issues/7), [#9](https://github.com/levibroeksma/dungeon-mastery/issues/9) | Implementation prepared; human review/merge pending |
| [E01-M01-07](https://github.com/levibroeksma/dungeon-mastery/issues/9) | P0 | [#3](https://github.com/levibroeksma/dungeon-mastery/issues/3) | Accepted selected Cloud path; merged in PR #1 |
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
