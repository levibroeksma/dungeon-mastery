# Technical trial feature: pre-install dependencycheck

This is an example specification and proposed issue/PR breakdown for
[E01-M02-03](../specifications/e01-m02-03.md), using the already approved scope
of [issue #21](https://github.com/levibroeksma/dungeon-mastery/issues/21), E01-M04.
It introduces no product feature, package, install path or extra requirement.
Detailed implementation choices below remain proposals until owner acceptance.
The example is a coverage/traceability exercise, not a new gate-completion claim.

## Source goal and local acceptance map

Goal: before package download/install/code execution, verify exact candidate
versions and the resolved locked graph using trusted evidence; reject unsupported
resolution instead of installing first. Source is #21's live acceptance criteria;
these local labels refer only to this example, not global task IDs.

| Local criterion | Source requirement from #21 | Observable proof still required |
| --- | --- | --- |
| P-1 | Nonexistent, too-young, untrusted/missing metadata and unreachable registry block | Positive exact candidate plus individual negative registry/provenance/age cases before install |
| P-2 | Transitive deviation blocks; 47h59 versus 48h covered | Complete selected direct/transitive graph and target/feature scope; one young entry rejects the whole request |
| P-3 | Previously validated unchanged locks reproduce without needless resolution | Exact input/evidence binding and the actual frozen-lock path, not only a parser fixture |
| P-4 | Normal agent/CI install paths call the gate first; visible/restricted bypass where possible | Demonstrate approved path ordering and a negative attempted bypass without executing unvalidated package code |
| P-5 | Unsafe preview/resolution blocks and is reported | Known unsupported input/error produces a blocking result with honest limits, no install-first fallback |

Approved boundaries: foundation only, no packages before the complete gate,
standard-library/bootstrap trust discipline, no paid resources/deployment and
owner-only PR merges. The [scope notes](../planning/approved-scope-notes.md) and
[coding standards](../contributing/coding-standards.md) remain authoritative.

## Proposed bounded work and dependency graph

All rows belong to source issue #21 and milestone E01-M04. Existing PRs are
reused instead of opening duplicate issues. Future descriptive unit names below
are proposals, not preallocated issue IDs or additional accepted requirements.
Read the actual live tracker before reusing this snapshot.

| Work unit / tracker link | Criteria supported | Dependencies / result contract | Verification / acceptance boundary |
| --- | --- | --- | --- |
| Policy/threat model [#46](https://github.com/levibroeksma/dungeon-mastery/pull/46) / issue #20 | P-1..P-5 constraints | Standards/bootstrap; define what counts as admissible evidence | Documentation assertions; does not implement or approve packages |
| Selected metadata predicates [#48](https://github.com/levibroeksma/dungeon-mastery/pull/48) | P-1, P-2 age predicate | Policy; pure exact candidate/time checks | Boundary/malformed/young-selected-entry fixtures; not authenticity or completeness |
| Canonical metadata transport [#49](https://github.com/levibroeksma/dungeon-mastery/pull/49) | P-1, P-5 transport failure | Predicates; bounded HTTPS metadata result | Redirect/error/encoding/size/clock tests; no package/artifact fetch or install authorization |
| Locked inventory/input binding [#51](https://github.com/levibroeksma/dungeon-mastery/pull/51) | P-3 input foundation; P-5 unsupported sources | Prior metadata work; exact declared locked entries/hashes | Parser/changed-input/unsupported-source fixtures; no full graph or artifact integrity claim |
| pending — graph-and-proof integration | P-1, P-2, P-3, P-5 | Authentic metadata plus locked inventory; prove coverage/source/checksum agreement and safe resolution | Missing edge/target/source/integrity and young transitive reject; unsupported modes stay blocked |
| pending — install-path enforcement | P-4, P-3, P-5 | Complete successful proof; controlled caller/input binding before every permitted install | Negative ordering/bypass/frozen-lock evidence; requires no unvalidated execution during proof |

The predicate/transport/inventory rows are bounded foundations, not collectively
sufficient evidence of all five criteria. Graph-and-proof integration and install
path enforcement remain explicit work. Unknown trustworthy resolution or release
evidence is a decision/limitation, not a reason to fetch a resolver prematurely.
Do not call P-3 complete from matching hashes alone or P-2 complete from a supplied
list containing only the packages a caller chose to disclose.

## Task record example

For the inventory row: parent technical feature/specification is #21 above;
milestone E01-M04; supported criteria P-3/P-5. Owned parser/tests/specification
only, consuming the parent's public metadata conventions. Root main; its draft
was based on #49 at b41a5b3f, with #48/#46 as ancestors. The result is immutable
inventory and exact-byte bindings, explicitly not an install permit. Use the
actual PR for current head/test evidence rather than treating this example as
an authoritative status feed. Security/source-completeness limits stay visible.

A prospective graph-integration task would use the same fields, name every
required parent/result and specify a failing completeness/integrity case before
implementation. Its test/runtime/tool command is proposed until actually
available and verified. If safe resolution cannot be shown, stop the affected
mode and report the missing proof; no new package or infrastructure is implied.

## Review and remaining status

At this example's preparation, #46 is awaiting owner merge; #48/#49/#51 are
dependent drafts. Their tests do not constitute owner approval or a complete
installation gate. Current #12 also waits for #50, #47 and the inherited #46
prerequisite. Retarget of one primary branch cannot waive the other dependency.
No tracker issue, task ID or release was created for the pending example rows.
Source criteria remain open until actual complete evidence and human acceptance.
