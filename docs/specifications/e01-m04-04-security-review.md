# E01-M04-04 — Repository security review

Status: implementation for owner review. Source: #23; prerequisites #8 and #21
accepted. Main 9f84c136 includes owner-merged #71. Follow the
[dependency policy](../supply-chain/dependency-policy.md), not a new approval flow.

## Goal and scope

Run one bounded local/CI review before package/quality execution: detect known
credential shapes in publishable Git files, query current GitHub global advisory
metadata for every distinct exact locked package, and review npm install hooks.
Use existing Python/Git only. Do not install a scanner, resolve versions, fetch
package artifacts, execute packages, deploy or create resources.

The supported lock graph is the existing npm/Cargo inspection profile. Unknown
sources, incomplete graphs, missing lock pairs, unknown schemas, inaccessible
advisories or truncated/paginated results block. A clean report is a point-in-time
observation; it does not replace the full pre-install age/source/graph/byte gate
or authorize scripts/builds. Cargo build scripts/procedural macros still need
archive/source review before any future build profile; dependency-only Cargo
materialization executes neither.

## Observable criteria

| Condition | Required result |
| --- | --- |
| Regular bounded publishable files and supported exact lock graph | Hash-bound report with current source/advisory evidence, no artifact or code execution |
| Synthetic GitHub token, AWS access identifier or private-key header | Block; report rule/path/line only, never matched value or source snippet |
| Changed input inventory during review, link, oversized/special/missing input | Block rather than silently omit |
| Direct, transitive or root-dev selected package | Query exact package/version in all supported advisory classes |
| Active advisory at any severity, including unknown/malware | Block pending disposition; never infer non-exploitability from age or lack of exploit code |
| Valid withdrawn advisory | Record source lookup; do not treat it as an active finding |
| Missing/malformed/redirected/paginated advisory evidence | Block; no stale report, alternate account/source or anonymous retry after auth failure |
| npm install hook/native gyp capability | Flag and block; explicit source/execution review required before a future supported exception |
| CLI/CI preflight fails | No subsequent package/compiler test stage runs |

## Design and verification

Scan tracked plus nonignored untracked candidate files, including binary bytes;
ignore no selected fixture/generated file. Require Git blob identity equality
between index and working-tree bytes; reject conflicts and drift without changing
any file/index for the caller. Preserve raw NUL path framing, including leading
whitespace; redact secret-shaped filenames. Ignored untracked local secrets and
Git history are outside this working-tree check. Bound files, individual/total
bytes and findings; unsupported coverage cannot produce a clean result. No
entropy heuristic, universal secret-detection claim or allowlist bypass.

GitHub's exact-version advisory filters are the authority; do not add a second
SemVer implementation. Query reviewed, unreviewed and malware classes, validate
and locally exclude withdrawn rows, and retain only fixed IDs/severity/type.
Use canonical HTTPS with TLS/proxy behavior preserved, reject redirects and
pagination, and keep credential values out of logs/files. Existing GH_TOKEN may
authenticate metadata only; it is never passed to package/compiler processes.

Severity/disposition and exception rules live in the security-review procedure.
Every active unresolved advisory blocks this first profile. Owner approval of
a documented exception does not create an executable bypass; no exception flag
is implemented. A fresh audit runs before each canonical TS CLI or explicit
fixture batch; the fixed compiler manifest/lock bindings and full installation
gate remain mandatory for each compiler check. No serialized approval is reused.

TDD: start from missing public review API, then synthetic findings, unavailable
sources, graph selection and redaction failures. Use independent review and
concrete CLI/CI/periodic-schedule assertions. Record actual commands, live lookup
observations and final current-head CI in the PR; do not close #23 before owner
acceptance or claim full Epic 1 completion.

## Implementation evidence

Red–green regressions reproduced trimmed leading Git paths, secret filenames,
staged-secret/staged-lock versus clean worktree drift, root lifecycle hooks and
nonfinite numeric overflow in registry JSON. One shared strict JSON loader now
preserves duplicate/nonfinite rejection across locks, registries, advisories and
archive manifests; its source remains bound in installer gate fingerprints.
The full dependency-free tooling suite passes 208 tests at this snapshot.
Live read-only advisory evidence: 2026-12-16T20:42:46Z TypeScript6.0.3 had no
active findings; 20:42:49Z lodash4.17.20 had four reviewed findings (two high,
two medium). The withdrawn unreviewed row was validated and excluded. No lodash
artifact/install/execution occurred. Source contract: github/rest-api-description
commit76c08e16301ac89683775fa478bd3ce75b15fb96, GET /advisories OpenAPI parameters.
Final native/local/CI proof and independent/fresh-context review belong in the PR.
Owner acceptance remains pending.
