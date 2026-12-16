# Epic 1 execution record

Snapshot after owner merges through PR #55 on 2026-12-16, at main
`409e605d1f79e4671cea46be90c9c4481d9de1a7`. Live issues/PRs and current owner
instructions remain authoritative; this record is not a permanent readiness grant.
Of 32 Epic 1 tasks (#3–#34), 13 are accepted/closed (#3–#14 and #20); 19 remain
open. M01/M02 documentation and M04 policy are accepted. The partial dependency
libraries do not complete #21, authorize installs or finish Epic 1.
The six [GitHub milestones](https://github.com/levibroeksma/dungeon-mastery/milestones)
map to M01–M06. No due date, release version, infrastructure or product scope added.

## Post-merge verification and next bounded work

| Merged PR | Accepted task or partial result | Merge in current main |
| --- | --- | --- |
| [#46](https://github.com/levibroeksma/dungeon-mastery/pull/46) | #20 / dependency policy | 38190f4418fcd7546c188a1853157e2a4b16f594 |
| [#47](https://github.com/levibroeksma/dungeon-mastery/pull/47) | #10 / instruction hierarchy and owner stacking decision | a088a46778fd7f470ba7de8e293b83ff3f6f23af |
| [#48](https://github.com/levibroeksma/dungeon-mastery/pull/48) | Partial #21 / metadata core | 2228230f8b668e01d9dc347f9aa76b36b4f3edba |
| [#49](https://github.com/levibroeksma/dungeon-mastery/pull/49) | Partial #21 / registry transport | b2b1e7481511e793c21875df34936981a3125646 |
| [#50](https://github.com/levibroeksma/dungeon-mastery/pull/50) | #11 / primary development workflow | 4a7d0eaf626e9c88d5ab6e8ae33466dcc41c059b |
| [#51](https://github.com/levibroeksma/dungeon-mastery/pull/51) | Partial #21 / locked-input inventory | e642389aadfc042c632b4d98cca9360ab5c4b034 |
| [#52](https://github.com/levibroeksma/dungeon-mastery/pull/52) | #12 / task decomposition | 697a4bc2005bce0d508e52bf4e3197e6f553494e |
| [#53](https://github.com/levibroeksma/dungeon-mastery/pull/53) | Partial #21 / registry declaration binding | 5fdb939008d6f9cdd0828415305be9a7b2061595 |
| [#54](https://github.com/levibroeksma/dungeon-mastery/pull/54) | #13 / TDD, debugging and review | 9364aab26d760d3549d6043b3a08d761d68fe070 |
| [#55](https://github.com/levibroeksma/dungeon-mastery/pull/55) | #14 / finding and evaluation procedure | 409e605d1f79e4671cea46be90c9c4481d9de1a7 |

For every row, the live PR reports merged_by=levibroeksma, merged=true and final
base main; each merge commit passes `git merge-base --is-ancestor <merge> HEAD`
at the snapshot. Merge timestamps preserve parent-before-child ordering. Remote
head enumeration after these merges returns only main: all ten work heads are
absent and develop has not been introduced. These observations establish final
retarget/merge/cleanup state, not whether a retarget was automatic or manual.
No agent performed these merges. No open PR remained at the observation point.

On this integrated revision, `python3 -m unittest discover -s tooling/tests -q`
passes all 88 tests. These dependency-free fixtures prove their covered behavior,
not live registry availability, graph completeness or installation safety.
The main-push [ID registry run](https://github.com/levibroeksma/dungeon-mastery/actions/runs/49748677811)
succeeded. Do not infer a main-push identity/dependency workflow run: their actual
PR evidence is in the merged PRs. Current future PRs still need their own CI.

Next P0 implementation remains #21: safe complete resolution/edge, target/feature
and manifest-range proof, artifact-byte verification, frozen-lock reproduction
and normal install-path enforcement. Metadata/source/checksum declarations and
input hashes alone are not that proof. Unsupported resolution or missing proof
blocks package changes; no package manager/download/install was used here.
#24 environment/budget design and #31 release/branching design now also have
accepted document prerequisites; follow their live criteria, keep unknown account
limits open, and obtain owner authorization before resources/costs/deployment.
#15's runtime tooling still depends on the full #21 gate. No product work begins.

This reconciliation is a one-file documentation follow-up to the merged tasks,
not a new roadmap task/ID or acceptance of remaining work. Its checks require:
32 unique queue rows, 13 accepted and 19 open, all ten merge links/revisions,
partial #21 marked open, current branch policy, retained historical evidence and
unchanged AGENTS/tooling/workflows. Assertions first fail for the missing snapshot,
then pass alongside bootstrap, identifier validation and diff checks. Actual
current-head PR CI and owner review/merge are required for this follow-up.

## Historical bootstrap evidence (initial validation)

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
3. PR #37 completed core templates (#7); #38 repository policy (#8), #39
   backend boundaries (#4), #40 frontend architecture (#5) and #45 standards (#6)
   were subsequently human-merged. Later agent/policy tasks and partial #21
   integrations are recorded in the current snapshot above.

Independent/root PRs use main during foundation, later protected develop for
normal work and main for releases. The owner's later decision permits dependent
implementation and draft PRs against real prerequisite branches. Keep them draft
until all prerequisite human merges and actual retarget, child diff, freshness
and current CI are verified; never merge a child into a work-parent branch.
See the [canonical lifecycle](../contributing/github-workflow.md#dependent-pr-lifecycle).
This supersedes this record's former no-stacks/wait-before-implementation text.
The bootstrap-preparation part of M01-01 preceded M01-07; later import/merge was
a separate step, avoiding a credential-gate cycle. No package installation or
product feature is authorized by completing these documentation tasks.

## Repository policy evidence (M01-06)

[ADR 0001](../adr/0001-persistent-pr-bases.md) records the approved policy and
configuration procedure. State reverified at the current snapshot (historical bootstrap merge retained below):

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

E01-M01-06 was accepted through human-merged PR #38; issue #8 is closed. Its acceptance evidence is recorded in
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
| [E01-M01-02](https://github.com/levibroeksma/dungeon-mastery/issues/4) | P0 | [#3](https://github.com/levibroeksma/dungeon-mastery/issues/3) | Accepted; human-merged in [#39](https://github.com/levibroeksma/dungeon-mastery/pull/39) |
| [E01-M01-03](https://github.com/levibroeksma/dungeon-mastery/issues/5) | P0 | [#3](https://github.com/levibroeksma/dungeon-mastery/issues/3) | Accepted; human-merged in [#40](https://github.com/levibroeksma/dungeon-mastery/pull/40) |
| [E01-M01-04](https://github.com/levibroeksma/dungeon-mastery/issues/6) | P0 | [#4](https://github.com/levibroeksma/dungeon-mastery/issues/4), [#5](https://github.com/levibroeksma/dungeon-mastery/issues/5) | Accepted; human-merged in [#45](https://github.com/levibroeksma/dungeon-mastery/pull/45) |
| [E01-M01-05](https://github.com/levibroeksma/dungeon-mastery/issues/7) | P0 | [#3](https://github.com/levibroeksma/dungeon-mastery/issues/3) | Accepted; human-merged in [#37](https://github.com/levibroeksma/dungeon-mastery/pull/37) |
| [E01-M01-06](https://github.com/levibroeksma/dungeon-mastery/issues/8) | P0 | [#3](https://github.com/levibroeksma/dungeon-mastery/issues/3), [#7](https://github.com/levibroeksma/dungeon-mastery/issues/7), [#9](https://github.com/levibroeksma/dungeon-mastery/issues/9) | Accepted; human-merged in [#38](https://github.com/levibroeksma/dungeon-mastery/pull/38) |
| [E01-M01-07](https://github.com/levibroeksma/dungeon-mastery/issues/9) | P0 | [#3](https://github.com/levibroeksma/dungeon-mastery/issues/3) | Accepted; human-merged in [#1](https://github.com/levibroeksma/dungeon-mastery/pull/1) |
| [E01-M02-01](https://github.com/levibroeksma/dungeon-mastery/issues/10) | P0 | [#6](https://github.com/levibroeksma/dungeon-mastery/issues/6), [#7](https://github.com/levibroeksma/dungeon-mastery/issues/7), [#9](https://github.com/levibroeksma/dungeon-mastery/issues/9) | Accepted; human-merged in [#47](https://github.com/levibroeksma/dungeon-mastery/pull/47) |
| [E01-M02-02](https://github.com/levibroeksma/dungeon-mastery/issues/11) | P0 | [#10](https://github.com/levibroeksma/dungeon-mastery/issues/10), [#20](https://github.com/levibroeksma/dungeon-mastery/issues/20) | Accepted; human-merged in [#50](https://github.com/levibroeksma/dungeon-mastery/pull/50) |
| [E01-M02-03](https://github.com/levibroeksma/dungeon-mastery/issues/12) | P0 | [#7](https://github.com/levibroeksma/dungeon-mastery/issues/7), [#10](https://github.com/levibroeksma/dungeon-mastery/issues/10), [#11](https://github.com/levibroeksma/dungeon-mastery/issues/11) | Accepted; human-merged in [#52](https://github.com/levibroeksma/dungeon-mastery/pull/52) |
| [E01-M02-04](https://github.com/levibroeksma/dungeon-mastery/issues/13) | P0 | [#11](https://github.com/levibroeksma/dungeon-mastery/issues/11), [#12](https://github.com/levibroeksma/dungeon-mastery/issues/12) | Accepted; human-merged in [#54](https://github.com/levibroeksma/dungeon-mastery/pull/54) |
| [E01-M02-05](https://github.com/levibroeksma/dungeon-mastery/issues/14) | P1 | [#8](https://github.com/levibroeksma/dungeon-mastery/issues/8), [#13](https://github.com/levibroeksma/dungeon-mastery/issues/13) | Accepted; human-merged in [#55](https://github.com/levibroeksma/dungeon-mastery/pull/55) |
| [E01-M03-01](https://github.com/levibroeksma/dungeon-mastery/issues/15) | P0 | [#6](https://github.com/levibroeksma/dungeon-mastery/issues/6), [#21](https://github.com/levibroeksma/dungeon-mastery/issues/21) | Open; remaining implementation/prerequisites first |
| [E01-M03-02](https://github.com/levibroeksma/dungeon-mastery/issues/16) | P0 | [#4](https://github.com/levibroeksma/dungeon-mastery/issues/4), [#5](https://github.com/levibroeksma/dungeon-mastery/issues/5), [#15](https://github.com/levibroeksma/dungeon-mastery/issues/15) | Open; remaining implementation/prerequisites first |
| [E01-M03-03](https://github.com/levibroeksma/dungeon-mastery/issues/17) | P1 | [#15](https://github.com/levibroeksma/dungeon-mastery/issues/15), [#24](https://github.com/levibroeksma/dungeon-mastery/issues/24) | Open; remaining implementation/prerequisites first |
| [E01-M03-04](https://github.com/levibroeksma/dungeon-mastery/issues/18) | P1 | [#15](https://github.com/levibroeksma/dungeon-mastery/issues/15), [#22](https://github.com/levibroeksma/dungeon-mastery/issues/22), [#25](https://github.com/levibroeksma/dungeon-mastery/issues/25) | Open; remaining implementation/prerequisites first |
| [E01-M03-05](https://github.com/levibroeksma/dungeon-mastery/issues/19) | P1 | [#15](https://github.com/levibroeksma/dungeon-mastery/issues/15), [#25](https://github.com/levibroeksma/dungeon-mastery/issues/25) | Open; remaining implementation/prerequisites first |
| [E01-M04-01](https://github.com/levibroeksma/dungeon-mastery/issues/20) | P0 | [#3](https://github.com/levibroeksma/dungeon-mastery/issues/3), [#6](https://github.com/levibroeksma/dungeon-mastery/issues/6) | Accepted; human-merged in [#46](https://github.com/levibroeksma/dungeon-mastery/pull/46) |
| [E01-M04-02](https://github.com/levibroeksma/dungeon-mastery/issues/21) | P0 | [#20](https://github.com/levibroeksma/dungeon-mastery/issues/20) | Open; partial libraries merged in #48/#49/#51/#53; full gate incomplete; installs blocked |
| [E01-M04-03](https://github.com/levibroeksma/dungeon-mastery/issues/22) | P1 | [#21](https://github.com/levibroeksma/dungeon-mastery/issues/21), [#4](https://github.com/levibroeksma/dungeon-mastery/issues/4) | Open; remaining implementation/prerequisites first |
| [E01-M04-04](https://github.com/levibroeksma/dungeon-mastery/issues/23) | P1 | [#21](https://github.com/levibroeksma/dungeon-mastery/issues/21), [#8](https://github.com/levibroeksma/dungeon-mastery/issues/8) | Open; remaining implementation/prerequisites first |
| [E01-M05-01](https://github.com/levibroeksma/dungeon-mastery/issues/24) | P0 | [#4](https://github.com/levibroeksma/dungeon-mastery/issues/4), [#6](https://github.com/levibroeksma/dungeon-mastery/issues/6) | Open; document prerequisites accepted; not yet implemented |
| [E01-M05-02](https://github.com/levibroeksma/dungeon-mastery/issues/25) | P1 | [#4](https://github.com/levibroeksma/dungeon-mastery/issues/4), [#21](https://github.com/levibroeksma/dungeon-mastery/issues/21), [#24](https://github.com/levibroeksma/dungeon-mastery/issues/24) | Open; remaining implementation/prerequisites first |
| [E01-M05-03](https://github.com/levibroeksma/dungeon-mastery/issues/26) | P1 | [#24](https://github.com/levibroeksma/dungeon-mastery/issues/24), [#25](https://github.com/levibroeksma/dungeon-mastery/issues/25), [#21](https://github.com/levibroeksma/dungeon-mastery/issues/21) | Open; remaining implementation/prerequisites first |
| [E01-M05-04](https://github.com/levibroeksma/dungeon-mastery/issues/27) | P1 | [#24](https://github.com/levibroeksma/dungeon-mastery/issues/24), [#25](https://github.com/levibroeksma/dungeon-mastery/issues/25), [#26](https://github.com/levibroeksma/dungeon-mastery/issues/26) | Open; remaining implementation/prerequisites first |
| [E01-M05-05](https://github.com/levibroeksma/dungeon-mastery/issues/28) | P1 | [#15](https://github.com/levibroeksma/dungeon-mastery/issues/15), [#16](https://github.com/levibroeksma/dungeon-mastery/issues/16), [#21](https://github.com/levibroeksma/dungeon-mastery/issues/21), [#8](https://github.com/levibroeksma/dungeon-mastery/issues/8) | Open; remaining implementation/prerequisites first |
| [E01-M05-06](https://github.com/levibroeksma/dungeon-mastery/issues/29) | P1 | [#26](https://github.com/levibroeksma/dungeon-mastery/issues/26), [#28](https://github.com/levibroeksma/dungeon-mastery/issues/28) | Open; remaining implementation/prerequisites first |
| [E01-M05-07](https://github.com/levibroeksma/dungeon-mastery/issues/30) | P1 | [#27](https://github.com/levibroeksma/dungeon-mastery/issues/27), [#28](https://github.com/levibroeksma/dungeon-mastery/issues/28), [#29](https://github.com/levibroeksma/dungeon-mastery/issues/29), [#23](https://github.com/levibroeksma/dungeon-mastery/issues/23) | Open; remaining implementation/prerequisites first |
| [E01-M06-01](https://github.com/levibroeksma/dungeon-mastery/issues/31) | P1 | [#8](https://github.com/levibroeksma/dungeon-mastery/issues/8), [#12](https://github.com/levibroeksma/dungeon-mastery/issues/12) | Open; document prerequisites accepted; not yet implemented |
| [E01-M06-02](https://github.com/levibroeksma/dungeon-mastery/issues/32) | P1 | [#31](https://github.com/levibroeksma/dungeon-mastery/issues/31), [#28](https://github.com/levibroeksma/dungeon-mastery/issues/28) | Open; remaining implementation/prerequisites first |
| [E01-M06-03](https://github.com/levibroeksma/dungeon-mastery/issues/33) | P1 | [#25](https://github.com/levibroeksma/dungeon-mastery/issues/25), [#31](https://github.com/levibroeksma/dungeon-mastery/issues/31) | Open; remaining implementation/prerequisites first |
| [E01-M06-04](https://github.com/levibroeksma/dungeon-mastery/issues/34) | P1 | [#14](https://github.com/levibroeksma/dungeon-mastery/issues/14), [#17](https://github.com/levibroeksma/dungeon-mastery/issues/17), [#18](https://github.com/levibroeksma/dungeon-mastery/issues/18), [#19](https://github.com/levibroeksma/dungeon-mastery/issues/19), [#23](https://github.com/levibroeksma/dungeon-mastery/issues/23), [#30](https://github.com/levibroeksma/dungeon-mastery/issues/30), [#32](https://github.com/levibroeksma/dungeon-mastery/issues/32), [#33](https://github.com/levibroeksma/dungeon-mastery/issues/33) | Open; remaining implementation/prerequisites first |

The original planning snapshots retain unchecked criteria. The live issues
contain scope, dependencies, acceptance criteria, evidence requirements and
explicit YAGNI overrides. Close only after actual evidence and human acceptance.
