# Pending decision: renew the existing disabled-hook disposition

Status: **owner decision required; not approved or implemented**. This request
unblocks the existing CI prerequisite for [#25 / PR #83](https://github.com/levibroeksma/dungeon-mastery/pull/83).
It starts no new Epic task. The original [owner-approved decision](README.md)
expired at **2026-12-24T13:33:20Z** and explicitly prohibits automatic renewal.

## Exact proposed decision

Renew that same narrow disposition until **2027-01-01T13:33:20Z**, exclusively
for the existing `tooling/vue-typecheck` graph, disabled `prepublish` declarations
of `csstype@3.2.4` and `vscode-uri@3.0.8`, and the already reviewed fixed native
Vue qualification role. Preserve the original package/source/SRI/decoded-command,
manifest/lock, physical-tool and execution-mode bindings. This adds no package,
hook, binary, role, remote service or deployment. No publisher hook may run.

The reviewed manifest remains SHA256
`f55420f9f1bbbade6e3102213b12555874132401b3f1f0af5dc87ec92966bd2b`;
the lock remains
`f0e61d8d2eb23fa881364e37940add0eba9310db36612c05080be033e9f33a34`.
The original decision retains the complete SRI and hook-command hashes. The
fixed script-free/offline/no-bin-link installer mode and clean private environment
remain mandatory. Compiler use still requires its separate existing byte-bound
source/execution qualification; this disposition alone never permits it.

If the owner approves this exact request explicitly, record actor/time/evidence
and update only the reviewed temporal bounds with regression checks. Repeat all
fresh graph, publication-age >=48h, advisory, source, physical-tool, archive-byte
and native-result gates at their actual boundaries. Changed bindings, unknown
hooks/gyp, new findings, incomplete evidence or another expiry still block.
There is no automatic renewal. Declining this request leaves the affected
package acquisition/execution blocked until a separately reviewed alternative.

## Observed blocker and limits

Fresh `security_review.py --project . --npm-runtime-caret --npm-runtime-peers`
completed at **2026-12-25T23:22:49.311008Z** with exit1, complete dependency
coverage, no dispositions and exactly the two original `install-capability`
findings above. The 228-file inventory SHA256 was
`01d0fd0d3583bbfedce4a68d75061e5b5801d9ba3fa36a7c322e168bc579bae1`.
This is the observed pre-change inventory, not clearance for this proposal or
a reusable installation permit. No dependency was installed or executed during
this review. The expiry constants and all enforcement remain unchanged.

The latest actual current-head run at discovery,
[CI51075035665](https://github.com/levibroeksma/dungeon-mastery/actions/runs/51075035665),
passed441 synthetic tests and its then-current security review on December22,
then stopped at changed official Rust source identities before native steps.
That separate source change is under review; this request does not waive it or
the still missing SDK build/local Worker runtime proof. PR #83 remains incomplete
and must not be merged on the strength of this decision alone.
