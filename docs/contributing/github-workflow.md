# GitHub contribution procedure

Scope: E01-M01-06, under [AGENTS.md](../../AGENTS.md) and
[ADR 0001](../adr/0001-persistent-pr-bases.md). This procedure applies the accepted
branch decision; it does not change release grouping or activate infrastructure.

## Before work and every mutation

Read the selected task, current specification and approved scope notes. Check
existing issues/PRs to avoid duplicate work. For the owner's continuous Epic 1
chain, follow [the execution loop](#continue-the-foundation-chain). Outside that
chain, independent work starts from the persistent base and dependent work may
start from its real prerequisite branch;
parent human merge and verified retarget/freshness are required before child
merge readiness.
Preserve other work and do not switch a shared GitHub account.

Follow [identity setup](../../tooling/identity.md), then run
`python3 tooling/verify-identity.py` before each commit, push or GitHub mutation.
The actor is levibroeksma, with its repository-local author/committer, verified
commit email and exact HTTPS origin. For connector operations, verify that
connection separately. On missing, wrong or unverifiable credentials, stop;
never fall back to another identity or bypass a hook.

## Branches and readiness

- Use a short-lived `<type>/<task-id>-<purpose>` branch (`docs`, `chore`, `fix`
  or `test` as appropriate); for example `docs/e01-m01-06-github-policy`.
- Start root PRs from current `main` during this foundation stage. Normal work targets
  `develop` only after it is introduced and its protection is verified; accepted
  release PRs target `main`. Do not create develop merely to open the next PR.
- Outside the continuous foundation chain, independent PRs share the appropriate
  persistent base. Dependent child PRs may
  target their real prerequisite work branch under the owner's later decision;
  use the dependent lifecycle below. This supersedes the earlier blanket ban
  on work-branch bases and waiting before dependent implementation.
- Before review readiness, recheck the actual base, prerequisite ancestry,
  scoped diff, exact commit identities, zero commits behind the target and all
  required checks. A check that passed before a head/base change is not proof
  for the current branch. Resolve the live target ref via fetch/ls-remote or
  GitHub's git/ref endpoint; do not compare only with the cached PR base SHA.
  Recheck if the target advances.
- Automated refreshes can rebase with the verified project identity. GitHub's
  Update branch merges use a platform committer; [ADR 0004](../adr/0004-verified-github-base-integrations.md)
  proposes a constrained verified-signature/parent-history path for them,
  effective after the correction is human-merged. Ordinary project committers
  and authenticated actions remain exact. If rewriting the owned work head is necessary,
  verify its remote SHA and use an explicit force-with-lease. Never force-push
  main/develop or overwrite another contributor's changes.

## Continue the foundation chain

The owner requests continuous, small Epic 1 PRs. During an active execution:

1. After the full actual CI passes on a PR's verified current head, start the next
   permitted bounded task. Do not stop implementation solely to await its merge.
2. Create an isolated child branch/worktree from that immediate predecessor's recorded
   head. Target its concrete work branch while it remains open. Record the
   predecessor PR/head, persistent root and every actual task dependency.
   Branch ordering does not replace dependency evidence.
3. Open a small draft PR once its specification and initial work are reviewable.
   Keep the diff specific to that task. Once its full current-head CI is green,
   repeat this loop for the next permitted task. Coordinate publication and keep
   parallel writers isolated under the root work-preservation rules.
4. If the predecessor was already human-merged before child publication, refresh
   against its actual merged base and target that verified base. Do not recreate
   a deleted work branch or claim that automatic PR retargeting occurred.
5. Keep every child draft until its dependencies are human-merged and the
   [dependent lifecycle](#dependent-pr-lifecycle) proves actual retargeting,
   child-only diff, live-target freshness and new CI. The owner merges top-down;
   agents never merge children into temporary parent branches or enable auto-merge.
6. Stop the affected operation for missing identity, package/security proof,
   authorization or required owner decisions. Continue independent authorized
   work where possible. Scope remains Epic 1 foundation, without product features,
   new costs/infrastructure or deployments. Notify only for a newly ready PR or
   a concrete owner action; do not repeat an unchanged request.

This owner-requested linear publication chain narrows the ordinary independent
base choice for this execution. The safeguards and actual dependencies retain
precedence. No webhook service, scheduler or persistent integration branch is
introduced by this procedure.

## Dependent PR lifecycle

1. Record the parent PR, its verified current revision, intended persistent root
   (main during foundation) and child-only specification/diff. Start in an
   isolated child worktree and base its PR on that real prerequisite branch.
   Keep the child draft while its parent is unmerged. Do not reference an
   unrelated peer branch as a shortcut or treat its work as owner acceptance.
2. The owner reviews/merges parents top-down toward the intended integration
   branch. Never merge a child into its temporary work-parent branch. Automatic
   head deletion remains enabled; agents neither merge nor enable auto-merge.
3. GitHub [documents automatic retarget after deleting a merged PR head](https://github.com/github/docs/blob/main/data/reusables/pull_requests/retargeted-on-branch-deletion.md):
   open same-repository PRs based on that deleted head move to the merged
   parent's base, not unconditionally to the default branch. Inspect actual
   parent merge, cleanup and child base; do not assume arbitrary deletion or
   a closed/fork PR follows this path. Multi-level stacks need the same check
   at each parent merge.
4. Verify the child's intended persistent target live ref, prerequisite result,
   child-only diff and current-head CI before marking it ready. A passing check
   from the old base/head is not current evidence. Squash/rebase parent merges
   may leave parent commits in child history: use verified-identity local
   rebase --onto from the recorded parent boundary when needed, inspect the
   resulting scoped diff, and use an explicit remote-SHA lease only on the owned
   child branch if rewriting. Preserve others' work; never force main/develop.
5. If GitHub did not retarget, explicitly retarget an open child to the verified
   intended base. If it closed unmerged, open a replacement preserving its work
   and incident evidence. Do not blindly restore/delete branches or claim a
   merge occurred. Revalidate identity before every GitHub/ref mutation.

The current platform-signed integration exception in Project identity supports
persistent main/develop bases only. Use verified-identity local merge/rebase for
work-parent refreshes until a separate scoped CI change supports them; do not
claim GitHub Update branch is universally supported for a child. ID registry
PR validation still uses current main and keeps source IDs pending; a stacked
PR does not publish final IDs. Neither restriction authorizes a gate bypass.

## Issues, labels and milestones

Use the [foundation-task issue template](../../.github/ISSUE_TEMPLATE/foundation-task.md)
for a bounded task and the [core specification template](../templates/specification.md)
for acceptance details. Link their common task ID and the actual prerequisite PRs.

The existing labels are `epic:01`, `priority:P0` / `priority:P1` and
`milestone:m01` through `milestone:m06`. Use the matching actual GitHub milestone:

| Milestone | Group |
| --- | --- |
| E01-M01 | Repository & Architecture |
| E01-M02 | Agentic Development |
| E01-M03 | Quality & Testing |
| E01-M04 | Supply Chain Security |
| E01-M05 | Infrastructure & Deployment |
| E01-M06 | Release Management |

Use an applicable existing scope/category label, such as `documentation` for a
docs-only task. Introduce another scope label only when it is actually needed;
do not create an unused taxonomy. Milestone membership does not prove a change
was accepted or define a production version. Detailed release grouping and
version derivation remain E01-M06-01/02; no deadline/tag/deploy is implied.
When preparing a milestone release, use the [release procedure](releases.md)
and its proposed acceptance/content rules. It adds no branch or deployment;
ADR 0001 and current owner decisions remain authoritative.

## PR evidence and human merge

Complete the [PR template](../../.github/pull_request_template.md): spec/scope,
verification, prerequisites/dependencies, migrations, security/cost, flags,
current branch readiness and review evidence. For inapplicable impacts write
"None" rather than leaving an ambiguity. Do not fabricate test output or review.
New direct/transitive packages wait for the pre-install dependency gate. This
policy introduces no dependency, migration, flag or deployment itself.

Use the smallest relevant tests/assertions and retain actual results. Review
correctness, scope, boundary/security implications and costs; keep unrelated
findings separate. The owner performs final review and merge. Approval count is
zero because this project uses the same account for agent-authored PRs and the
owner; GitHub cannot mechanically distinguish those two roles or accept a
self-approval. Do not mark human review complete based on the account name.

Required Project identity, strict up-to-date branches, PRs, no bypass actors,
and deletion/force-push protections are verified in the effective main rules.
See ADR 0001 for settings/evidence. Later CI gates become required only when
implemented. Never enable auto-merge, push directly to integration branches or
override a failed check. Templates are authoring guidance, not a completeness
validator. The agent's ordinary credential must not gain administration rights.

After a human merge, confirm the PR is merged, the work head was removed and
the persistent base remains. Automatic head deletion is enabled. Only then
record task acceptance/closure if its criteria have evidence; do not complete
the milestone or epic merely because one PR merged. Revalidate settings when
the environment, credential, ruleset or persistent branch setup changes.

## Collision-prone identifiers

Keep new locally allocated IDs pending when parallel branches/merge ordering
could collide. This covers ADRs and future namespaces, not just this incident.
Use stable descriptive references and the [ADR pending format](../adr/README.md);
no manual next-number reservations or per-PR register rows. PR CI validates;
main CI assigns from integration history and publishes a revision-specific
catalogue. Source paths stay stable; no bot commits or automatic PR merges.
Existing published IDs, external/provider IDs and approved roadmap IDs retain
their meaning. Add a future namespace's bounded CI allocation/check only when
needed, with its uniqueness/retirement/compatibility and retry/merge-order tests.
The [specification](../specifications/ci-identifiers.md) is authoritative.

ID registry is additional CI, using read-only contents permission and standard
Python/Git. The existing required Project identity check remains unchanged.
After a real ID registry run exists, the owner can select ID registry from
GitHub Actions as another required check in protected-branches. Do not claim
that setting is active until it has been saved and read back.
