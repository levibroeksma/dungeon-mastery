# ADR pending — Release the complete reviewed integration interval

ID: pending

Status: Proposed. Date: 2026-12-16 UTC. Task: E01-M06-01 / #31.
Specification: [milestone acceptance](../specifications/e01-m06-01.md).
Owner acceptance is pending. This supplements, rather than replaces,
[ADR 0001](0001-persistent-pr-bases.md) and its later stacked-draft amendment.

## Context and options

A complete milestone can share develop with incomplete work from another one.
Issue labels alone cannot describe all commits or their dependencies. The owner
requires small DB/backend/frontend PRs, private development acceptance, exact
release contents and human merges. Foundation still uses main; develop has not
been introduced. No production resource or deployment is authorized here.

| Option | Benefit | Cost or limitation |
| --- | --- | --- |
| Infer a release from milestone/PR labels | Little bookkeeping | Misses unlabeled commits, dependencies and incomplete work already on develop |
| Select commits into additional release branches | Can separate overlapping scope | Adds branch/backport/cherry-pick procedures and extra compatibility proof; no demonstrated need yet |
| Review the complete main-to-develop interval | Uses the accepted branch direction and exposes every included change | A partial milestone on develop can delay another release |

## Proposed decision

Use the complete reviewed integration interval. The
[release procedure](../contributing/releases.md) is the operational source.
A release packet binds live main and develop revisions, the entire commit set,
PR/milestone/criterion mapping, net diff, current checks and private development
acceptance for that head. Labels help locate work; they do not select content.

Hold a release containing incomplete scope. Wait for acceptance or prepare
owner-reviewed revert PRs, then prove the remaining dependency graph, net diff,
data/migration compatibility and private development acceptance again. A revert
commit does not erase original history or undo an applied database migration.
Feature flags alone do not waive completion or make partial schema/code safe.
Do not silently cherry-pick around the gate or create an extra release branch.
Revisit that choice through a separate scoped decision if holding releases
becomes a demonstrated problem.

Introduce protected develop only when normal work actually needs it; this PR
creates no branch. The owner merges a release PR from develop to main only
after the complete packet passes. Preserve develop after merge under ADR 0001.
A merge to main is not a deployment authorization or production provisioning.
Version/tag generation and automated release gates remain separate #32/M05 work.

## Consequences, verification and open questions

Small component PRs remain composable and backwards-compatible. Parallel drafts
follow ADR 0001; a release depends on their owner merges and integrated result,
not on independent green checks alone. New develop/main commits invalidate the
recorded release packet; no implicit approval extends to a moving head.

The tradeoff is intentional release coupling while shared develop contains
partial work. No new service, package, infrastructure, deployment or cost is
introduced. Verify with the three-scope-PR example, overlap/ref-change/missing
access cases and disposable Git compare exercise in the release procedure.
These are documentation assertions, not claims of deployed acceptance or CI
runtime enforcement of release contents. Existing protections remain mandatory.

Open questions: none for this minimal proposal. Real environment/account proof,
release version and automation are deliberately owned by their existing tasks.
Decision evidence: pending owner review/merge of this proposal.
Supersedes / superseded by: None. ID remains pending for main CI allocation.
