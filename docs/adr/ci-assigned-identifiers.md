# ADR pending — Assign collision-prone identifiers in CI

ID: pending
Status: Accepted owner decision on 2026-12-15; implementation awaits human PR
review/merge. Specification: [CI identifiers](../specifications/ci-identifiers.md).

## Context and decision evidence

The owner observed PR #40 could not use Update branch after #39 merged. Both
changed the ADR register. Their numbers differed; shared reservation/index text
still conflicted. The owner's explicit decision is that ADRs stay pending until
CI allocates an ID, and that this applies to anything else with the same risk.
Existing published IDs and links are preserved.

## Options and decision

Manual reservations still need coordination and shared-file edits. Assigning a
number in PR CI still races with other unmerged PRs. A write-enabled CI bot would
need protected-branch writes or extra generated PRs and would change the current
human-only merge model. Derive IDs read-only after the owner's main merge instead.

New records use stable descriptive paths and pending source markers. PR CI checks
them without assigning numbers; main CI reconstructs the catalogue from immutable
first-parent history, preserves legacy IDs and allocates new ones in merge/path
order. The definitive catalogue is the CI job summary/log for that revision.
Reruns and delayed older runs cannot change a newer revision's assignment.
Source placeholders remain resolvable through the catalogue; links never need
renaming. An ID is not decision approval. Assigned ADRs cannot be deleted/renamed;
record supersession explicitly. Changing this storage/retention policy needs review.

## General scope and consequences

Apply the pending/CI rule to every future locally allocated identifier namespace
where parallel branches or merge ordering could collide. Use stable descriptive
references until its CI allocator/check exists. Do not hand-assign a final ID or
rely on a shared reservation file. Provider-assigned GitHub IDs and existing
approved roadmap IDs are already authoritative, not new local counters.

Implement only the demonstrated ADR namespace now. A future case must specify
its uniqueness scope, legacy compatibility, stable references, allocation order,
retirement policy and concurrency/retry tests before adding its own bounded CI
support. No generic ID service, database, packages or paid resources are added.

## Verification and limits

Real synthetic Git histories test both parallel merge orders, deterministic
replays, legacy gaps, several records per merge, pending PR reports and rejection
of manual numbering, removed/renamed history, malformed records and missing base
history. CI is read-only and writes only its run report. The Project identity
workflow and owner-only PR merge rule remain unchanged. The new ID registry
check is not claimed required by the ruleset until the owner selects it after
an actual run exists. Source repository text does not receive numeric rewrites.

Supersedes: the manual next-number/reservation procedure in the ADR register.
Open questions: none blocking this bounded ADR implementation.
