# Prepare a milestone release

Use this procedure when grouping scope PRs for release or reviewing a release
candidate. Status: proposed in [the release-content ADR](../adr/milestone-release-contents.md),
under [#31's specification](../specifications/e01-m06-01.md); owner acceptance
pending. [ADR 0001](../adr/0001-persistent-pr-bases.md) and the
[GitHub procedure](github-workflow.md) remain authoritative for identity, branches,
stacked drafts, current checks and owner-only review/merge.

## Establish milestone readiness

1. List the milestone's approved tasks, criteria and required dependencies. Keep
   their small DB/backend/frontend PRs separately reviewable. The owner merges
   prerequisites first; dependent drafts follow the existing lifecycle.
2. Verify each required criterion and dependency has acceptance evidence and
   owner merge. Explain scope changes explicitly; a closed issue, label or agent
   report alone is insufficient. Resolve any blocking P0/P1 finding affecting the
   release. Do not declare the entire Epic complete from one finished milestone.
3. Verify the integrated DB/API/web contracts and backwards compatibility at
   the candidate revision. Reuse scoped checks; individual component green runs
   do not prove integration. Include applicable migration and rollback limits.
4. Test and obtain owner acceptance in **afgeschermde deployed development** for
   that exact head. Record authenticated/private access and synthetic-data proof.
   Missing environment access or an unknown deployed revision blocks real release
   readiness. Local tests or a simulated release remain useful partial evidence;
   label them as such. M05 defines provisioning/access and deployment permissions.

Foundation PRs continue to target main. This procedure does not introduce develop,
provision production or require actual deployment to review foundation documents.
Once normal work has an owner-approved protected develop, release candidates
follow develop → private development test/acceptance → main. No separate T/A or
staging environment is created.

## Bind the complete release contents

Use the following packet in the release PR body; no shared counter or dashboard:

| Evidence | Record |
| --- | --- |
| Revisions | Live main base `B`, live develop head `H`, repository and acquisition time; full SHAs, not mutable branch names alone |
| Complete contents | Every commit in `B..H`, net diff `B` to `H`, linked scope PRs and their actual merge revisions; use merge history and diff when squash changed commit identities |
| Scope mapping | Map every included change to accepted milestone criteria or an explicitly reviewed correction/revert; include every milestone represented in the interval |
| Readiness | Criterion/dependency acceptance, applicable integrated checks at `H`, private development revision/access/test/owner acceptance, migration/deployment/recovery evidence and open blockers |
| Review | Owner review of this exact packet/head; missing data or failed/currently pending checks block readiness |

After the identity gate, fetch and inspect the real refs; the
[GitHub procedure](github-workflow.md) supplies the full verification sequence.
With `B` and `H` replaced by the recorded **full commit SHAs**, inspect:

```sh
git merge-base --is-ancestor B H
git log --reverse --format='%H %s' B..H
git diff --stat B H
git diff B H
```

The placeholders are explanatory, not literal runnable refs. Require live main
as an ancestor of the candidate. When it is absent, use an owned refresh branch
and an owner-reviewed PR into develop through the verified workflow. Never push
directly to main/develop or rewrite those integration refs. These read-only commands enumerate history/diff, not acceptance.
Inspect all commits and actual content: do not filter by milestone labels,
first-parent history, author, directories or a desired PR list. A newly introduced
commit without reviewed scope mapping blocks the packet.

Open the develop → main release PR for owner review only when the milestone and
complete interval satisfy the gates. A draft can track unfinished preparation;
it is not release-ready. The owner alone merges after current-head CI and strict
freshness pass. Recheck both live refs and the private development revision
immediately before readiness/owner merge. Any base/head change invalidates this
packet: recompute scope/diff, rerun affected checks and repeat affected acceptance
for the resulting exact head. Never apply an earlier acceptance to a moving head.

## Handle overlap and recovery

If `B..H` contains incomplete scope from another milestone, hold the release,
even when all labels for the requested milestone look complete or a flag is off.
Wait for that scope's acceptance or prepare small reviewed revert PRs to develop.
List both original and revert commits in the new packet. Prove the net removal,
remaining dependencies and database/migration state before repeating integrated
and private development acceptance. Reverting files alone does not undo an
applied migration or side effect. If that proof is missing, keep the release
blocked; no reset/force-push, silent cherry-pick or automatic exception.

After the human merge, verify main's actual merged revision and that protected
develop persists. Reconcile histories through the existing verified PR workflow
before new work/release checks; do not assume a squash merge preserved ancestry.
Follow M05/#32 for any subsequently authorized deploy/version operation. A merge,
label or feature flag does not authorize public access, paid resources, production
provisioning or a deployment; those need their applicable proof/owner permission.

## Three-PR example and negative cases

This is a synthetic normal-work scenario, not real project activity. Assume
protected develop and approved private development exist. `B`, `D`, `A` and `W`
are explanatory commit aliases, not reserved identifiers or actual PR numbers.

| Step | Scope PR in milestone Alpha | Result |
| --- | --- | --- |
| `B → D` | DB adds a backwards-compatible synthetic table | Owner accepts/merges; API/web can still run against the previous contract |
| `D → A` | API adds the matching adapter/contract | Owner accepts/merges after DB dependency; existing clients remain compatible |
| `A → W` | Web adds the corresponding caller | Owner accepts/merges after API dependency; integrated private-development acceptance covers `W` |

Alpha can enter owner release review only with **all three** PRs/criteria accepted,
the complete `B..W` contents mapped and green/current checks plus exact-head
private-development acceptance. The agent neither merges nor deploys.

| Change to the scenario | Required decision |
| --- | --- |
| Web PR or integrated acceptance is missing | Alpha is incomplete; keep release draft/blocked |
| A partial Beta change is merged between API and web | Beta is included in `B..W` even if unlabeled; hold Alpha's release until Beta is accepted or removal/recovery is reviewed and revalidated |
| A Beta revert restores the tree but DB state is unknown | Hold; a matching tree is not migration/recovery proof |
| develop advances after acceptance of `W` | Old packet is invalid; inspect all new commits and repeat affected checks/acceptance at the new head |
| main advances after recording `B` | Refresh candidate against live main, recompute packet and revalidate the resulting revision |
| Only local tests exist; private environment is unavailable | Record partial/simulated evidence; real release remains blocked |
| Release PR is human-merged | Verify main and surviving protected develop; do not infer a deploy, new tag or Epic completion |

Validate the commit-boundary behavior with a disposable local Git repository:
create main at `B`, branch develop, add the three scope commits and an unlabelled
partial Beta commit between API/web. Assert `git log B..H` includes Beta and the
net diff contains it. Add a reviewed-removal **fixture** commit: assert Beta's
file disappears from the net diff while both Beta history entries remain in the
commit set. Advance main and assert the former head lacks that new base ancestry.
This exercise proves Git selection semantics; it grants no real release approval.
