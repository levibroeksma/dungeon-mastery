# ADR 0004 — Verify GitHub base integrations separately from work committers

Status: Proposed correction for owner review/merge. Date: 2026-12-15 (UTC).
Specification: [verified base integrations](../specifications/github-branch-updates.md).

## Context

PR #37's update commit 85e757a and PR #39's update commit 7f05b0a have the exact
project author and a GitHub/web-flow committer. GitHub reports their signatures
as verified with reason valid. The original CI requires the project identity
in both author and committer fields and never reads verification, so it rejects
these legitimate platform-generated merges. Signing is working; the policy
implementation conflates project authorship with the platform's integration role.

Rebasing repairs a branch's metadata but does not correct this false positive.
The actor/author ownership requirement and ordinary commit identity must remain
strict. The accepted persistent-base/required-check policy in ADR 0001 remains.

## Options and decision

| Option | Result / limitation |
| --- | --- |
| Require manual verified-identity rebases exclusively | Retains the old predicate but makes GitHub's normal base-update flow fail repeatedly |
| Allow any GitHub committer or any verified signature | Too broad: neither alone establishes owner authorship and a protected-base integration |
| Verify a constrained GitHub base-integration role | Supports legitimate updates while retaining exact work identity and requiring independent API proof |

Propose the third option. It is an explicit exception to the work-committer
predicate, not a second project login, signing service or new write credential.
Owner acceptance is pending the correction PR's human review/merge.

## Required proof

All ordinary commits still require the exact project author/committer metadata
and GitHub account associations. The workflow actor remains levibroeksma, and
the repository remains levibroeksma/dungeon-mastery. For a non-project committer,
accept only when all of the following hold:

1. The commit author is still Levi with the verified project noreply address,
   associated with levibroeksma / account ID 48326596.
2. Both the PR commit listing and immutable commit lookup identify committer
   GitHub / noreply@github.com as web-flow / account ID 19864447. The looked-up
   SHA matches the checked PR commit.
3. GitHub's verification attestation is verified=true and reason=valid, with
   signature and payload present. No local key-management infrastructure is
   added and fixture signatures are not represented as cryptographic proof.
4. Exactly two distinct parents: first is another checked commit in this PR;
   incoming parent is in the actual main/develop base history.
5. The PR belongs to the project owner and same source/target repository, with
   a persistent base. Its current head is in the checked PR commit set.
6. Read the current base ref, then compare the incoming parent against that tip.
   The merge base must be the incoming parent, with zero commits behind it and
   ahead/identical ancestry. The cached PR base SHA is not used as live evidence.

No proof or API failure is a bypass. Arbitrary signed commits, single-parent
web edits, other authors/accounts, fork PRs, unrelated merge parents and malformed
proof remain rejected. Multiple valid historical base integrations can coexist
when main later advances; freshness before merge is still enforced separately
by strict required status checks and branch-readiness verification.

## Verification and trust boundary

The existing workflow CLI seam first reproduced the rejection, then tested the
positive integration and negative signature/identity/context/ancestry cases.
The proposed workflow also accepts PR #39's unchanged actual GitHub proof data.
Ordinary identity-rejection tests are retained. The workflow keeps read-only
contents/PR permissions and executes no PR source code or checkout.

This trusts GitHub's API signature verification and account association; it does
not implement independent cryptographic verification or guarantee content is
correct. Code review remains necessary, including merge/conflict-resolution
changes. No claim is made that signature validity replaces human approval.

## Consequences

GitHub-generated base merges gain additional read-only API lookups; ordinary
commits use the original exact-identity path. Unavailable proof fails closed.
GitHub account/verification schema changes require review rather than silently
accepting another identity. The local credential/commit guards remain unchanged.

GitHub Update branch can work after this correction is human-merged into main.
Verified-identity rebases remain available for automated refresh/conflicts, with
an explicit lease only on owned work heads. No main/develop force push or agent
PR merge is permitted. Readiness must compare against the live target ref, not
an old PR payload's base SHA.

Open questions: none blocking the bounded correction. Supersedes only ADR 0001's
earlier assumption that every GitHub-committed base integration must be rejected;
its persistent bases, required CI, strict freshness and human merges remain.
