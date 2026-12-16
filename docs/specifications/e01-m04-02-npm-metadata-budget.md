# Canonical npm metadata budget — TypeScript prerequisite

Status: Implemented proposal; owner review/merge pending. Partial #15 prerequisite,
#21 follow-up. Base main `e7b472f7` includes owner-merged #68. No compiler or
external package installation is authorized by metadata acceptance alone.
Decision: [per-origin budget ADR](../adr/npm-metadata-budget.md).

## Observable criteria

| Criterion | Condition | Required result |
| --- | --- | --- |
| BUDGET-1 | Canonical npm packument requested | Accept a full valid response through exactly 16 MiB, with or without Content-Length; one bounded read of limit+1 |
| BUDGET-2 | npm response exceeds 16 MiB | Reject declared oversize before body read, or streamed oversize before JSON/evidence; no partial permit or automatic limit increase |
| BUDGET-3 | Cargo version/dependencies or other requested origin | Retain 2 MiB limit; a response URL, redirect or lookalike origin cannot select the npm budget |
| BUDGET-4 | Larger response is malformed, missing age or wrong/young identity | Preserve JSON duplicate/non-finite rejection and exact identity/publication/48-hour checks; size acceptance is not evidence acceptance |
| BUDGET-5 | Transport or source differs | Existing fixed endpoint, TLS, JSON/identity encoding, redirect, length consistency, clock, timeout and sanitized failure behavior stay intact |

## Evidence and bounds

The existing 2 MiB reader rejected TypeScript metadata. A metadata-only GET-header
observation reported 16,068,406 bytes on 2026-12-16 UTC; no body/artifact was read
in that diagnostic. That observation justifies proposing a fixed npm budget,
not unbounded transport or a floating automatic exception.

New hermetic positive tests failed before implementation. They cover npm exact
16 MiB and limit+1, Cargo exact 2 MiB and limit+1 at both version/dependency
endpoints, declared/undeclared lengths, lookalike/response origins and strict
large-document metadata failures. Existing request tests now assert each actual
per-origin read bound instead of the former shared npm/Cargo constant.

After green tests, the production age-only client read the full canonical
TypeScript 5.9.3 packument using its default real UTC clock: publication
2025-09-30T21:19:38.784Z, retrieval 2026-12-16T19:43:59.481713Z. This proves metadata
transport/identity/age for that observation, not graph/artifact/installation or
compiler-execution approval. Installed publisher override selection is a separate
independent correction; no TypeScript version is selected for project use here.

The 16 MiB budget is per npm response, not an aggregate graph, process-RSS or
CPU bound. JSON decoding can allocate more memory; the 15-second socket timeout
is still not a total lookup deadline. Oversized future packuments still stop.
Cargo/default responses stay 2 MiB, input files 2 MiB and artifact checks retain
their own limits. No compression, cache, retry, mirror or abbreviated/per-version
publication-time substitute is added. No package artifact was acquired/installed.
No product, resource, deployment, migration, flag, tool or cost change.
