# Native Vue quality checks with the approved disabled-hook disposition

Status: implementation under verification; owner review pending. Task: #15, remaining Vue route.
Base: main216d2b4bd5f8548876157042e59542765bef73c5. One coherent PR includes
metadata/disposition safeguards, physical npm qualification, fixed tool inputs,
actual Vue checks and positive/negative evidence; internal steps are not PRs.

## Authorization and boundaries

Owner levibroeksma merged PR #79 at 2026-12-17T16:14:51Z, approved head
012c7167190778f115d9dee6fbddd0fb4d9c213c, merge216d2b4bd5f8548876157042e59542765bef73c5.
Its first paragraph explicitly defines that merge as the requested approval of
[the exact proposal](../supply-chain/reviews/vue-typecheck/README.md).
No declining/proposal-only comments or reviews were present at verification.
Expiry remains 2026-12-24T13:33:20Z. This is not permission to run either hook,
link package bins, weaken age/bytes/advisories or reuse an old report.

The disposition implementation is separately reviewed before any real candidate acquisition.
After dependency-only materialization, review the verified compiler bytes and
execution role before loading package code.
It must bind all relevant graph contexts, exact approved bytes, source/SRI and
hook command hashes; keep original findings plus their disposition in reports;
qualify the provided physical npm in fixed script-free/offline/no-bin mode; and
reject drift/expiry before artifact acquisition. No general allow-hook flag.
The real fixed graph is installed only through the fresh full gate. Compiler
execution is a separate reviewed role within this same PR, after package bytes
and entrypoints are verified. No product feature or application execution.

## Observable acceptance

| Condition | Result |
| --- | --- |
| Missing/unapproved root/profile/graph, source/SRI/command drift or expiry | Hook finding stays blocking; no candidate acquisition |
| Same package selected by another unapproved graph | No transfer of the disposition |
| Fresh known two disabled findings in exact approved context | Report original finding plus exact approval/mode/expiry and fresh physical tool proof |
| Other hook/gyp/advisory or missing source evidence | Block without fallback |
| Changed physical tool or failing disposable qualification | Block before candidate acquisition/native materialization |
| Exact graph in fixed new tooling/vue-typecheck root | Full current source/peer/age/SRI/archive/input/result proof before fixed offline npm; unchanged reviewed bytes |
| Valid bounded script-setup TS SFC + separate pure logic tests | Format/lint/strict official vue-tsc+strictTemplates and native logic tests pass |
| Script/template/prop/event type errors, lint/format/test failures | The actual appropriate stage fails; no blanket-rejection proof |
| Changed source/config/driver/compiler payload | Reject, including after a failed check |
| Local and CI | Same production commands and closed synthetic qualification batch; no old serialized approval/cache |

Use official Vue/vue-tsc typings and APIs, not handwritten virtual TS or type
shims. Keep the profile explicit: reviewed regular .vue/.ts sources; script-setup
lang=ts; no styles, custom plugins/blocks/config/extends/external src/assets.
Basic SFC whitespace plus public TS script formatting is not a full template
formatter. AST lint/strict checking and conservative unsupported-feature stops
must retain normal English display text. A separate dependency-free logic/
subtree executes native tests using the existing TypeScript routine; Vue
application code itself is not executed. Document actual supported boundaries.

## Plan and proof

Internal TDD slices: exact fresh hook evidence; scoped expiring disposition;
provided npm qualification; bound materializer; actual official compiler driver.
Independent agents own isolated files/worktrees; the coordinator reviews and
publishes once. Default discovery runs nonnative tests. Actual qualification uses
fresh full proof and a closed fixture batch snapshotted before materialization,
with immutable compiler/config/source checks across every case. The batch is
one invocation, not a saved permit for later calls. Public checks always start
fresh. Record source/entry hashes, exact commands, failures and current CI.

No new paid resource, infrastructure, deployment, data/migration or ID namespace.
No package setup before gate qualification. Keep other work and owner-only merge
controls. One task/working outcome is the default PR boundary; split only a
necessary preceding owner decision or a genuinely independently useful result.
