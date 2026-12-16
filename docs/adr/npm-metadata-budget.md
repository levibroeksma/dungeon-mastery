# ADR pending — Bound canonical npm packuments separately from Cargo metadata

ID: pending

Status: Proposed. Date: 2026-12-16 UTC. Work: #15 prerequisite / #21 follow-up.
Specification: [metadata budget](../specifications/e01-m04-02-npm-metadata-budget.md).
Owner acceptance/merge pending; this does not approve any package installation.

## Context and options

The shared 2 MiB metadata cap blocks full TypeScript packuments. A canonical
metadata GET-header observation showed 16,068,406 bytes. Publication timestamps
come from the complete packument; a smaller exact-version or abbreviated response
must not silently replace that authoritative age evidence.

| Option | Benefit | Cost / limitation |
| --- | --- | --- |
| Keep shared 2 MiB | Smallest response budget | Blocks the observed compiler metadata and cannot establish its age through the supported path |
| Unbounded/global larger response or alternate metadata | Avoids this rejection | Expands unrelated origins or loses publication proof; no approved rationale |
| Fixed 16 MiB for canonical npm requests, retain 2 MiB elsewhere | Reads the observed full response while preserving explicit origin-specific bounds | Up to eight times the former npm payload per request; additional decode memory/CPU |

## Proposed decision

Choose the third option. Derive the budget from the **requested** canonical
HTTPS npm origin used by the existing endpoint generator, before response reads.
No user flag, environment variable, response header/final URL or package field can
raise it. Cargo exact-version and dependency endpoints retain their 2 MiB budget.

Check declared Content-Length before reading and enforce actual limit+1 reads
without a length header. Keep all existing source/redirect/encoding/strict JSON,
identity, publication age, clock and sanitized-error checks. Do not fetch an
artifact or approve an install just because metadata fits. If npm metadata grows
beyond 16 MiB, stop again rather than raising the cap or selecting a fallback.

## Consequences and verification

The larger per-response bound accepts the observed full package history, not
its entire dependency graph or executable code. It does not impose a total graph
network/memory/time budget, bound decoder RSS or attest a package publisher.
Existing socket timeout and later graph/artifact/install checks remain separate.
No Cargo, input-file or artifact-size allowance is broadened.

Hermetic public-client tests exercise both bounds and their exact boundaries,
pre-read/streamed rejection and large-body semantic failures. A metadata-only
live age lookup after tests demonstrates the canonical TypeScript response with
no artifact download/install; keep it separate from deterministic CI evidence.
No dependency/tool/plugin or paid resource is installed, and no deployment occurs.
The current registry specification's shared-cap wording is amended by this
specification; its historical slice evidence remains historical.

Open questions: no blocker for this bounded transport proposal. Any real compiler
selection, complete pre-install packet and execution mode require later proof.
ID remains pending for main CI; no manual reservation or shared index edit.
