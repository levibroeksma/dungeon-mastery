# Verified GitHub base integrations in the identity check

Status: correction proposed for owner review/merge. Trigger: the valid signed
base-update commits on PR #37 and PR #39 failed the exact-committer check.

## Problem and intended behavior

GitHub generates a base-integration merge with project account levibroeksma as
author and GitHub/web-flow as committer. The observed signature is verified with
reason valid. The existing check ignores verification and requires the human
account in both roles. This misclassifies a legitimate platform-generated merge.

Ordinary work commits and authenticated project operations keep the existing
project-only identity policy. The proposed exception is restricted to verified
GitHub base-integration merges; it does not accept arbitrary signed commits.

## Acceptance criteria

- The workflow actor, repository and every commit author retain the exact
  project identity checks. Ordinary committers retain those exact checks too.
- A web-flow candidate must have GitHub account ID 19864447, Git committer
  GitHub / noreply@github.com, and matching immutable commit proof from GitHub.
- GitHub must report verified=true and reason=valid with signature and payload
  present. This relies on GitHub's verification attestation, not new local key
  management or a claim that fixture signatures are cryptographically checked.
- Exactly two parents: the first is a checked commit from this PR; the second
  is in the actual main/develop base history of this same-repository owner PR.
  Fetch the current base ref; the cached PR base SHA is not freshness evidence.
- Missing/unverifiable proof, API failures, other actors/accounts/authors,
  ordinary web-flow commits and unrelated parent history fail closed.
- Read-only permissions, no PR code checkout/execution, required-check identity,
  strict freshness, human review/merge and local credential guards are retained.

## Verification

Test the actual workflow through its existing CLI seam. First reproduce the
valid base-update rejection; then verify the positive case and negative signature,
identity, parent, repository and API-proof variants. Replay current PR #39's real
GitHub metadata through the proposed workflow. Keep ordinary rejection tests.
No package installation, deployment or write credential is needed.

This changes a narrow CI policy interpretation and requires owner review/merge
before it governs main. [ADR 0004](../adr/0004-verified-github-base-integrations.md)
records the policy rationale. No independent local cryptographic verification or
automatic content-review guarantee is claimed; signature/identity checks do not
replace review of the merged code.
