# Cargo metadata-only disposable qualification

Status: implemented boundary fixture; native qualification pending source review and CI.
Source authorization: bounded INTERNAL #25 foundation subtask in PR #83.

## Goal and scope

Qualify the provided physical Linux Cargo and rustc for the fixed
`cargo generate-lockfile` operation against a disposable, first-party sparse
registry. This is evidence about this synthetic operation and these exact tool
bytes. It does not select or approve any real dependency, tool installation,
SDK, Worker target, package execution, or general Cargo mode. The existing
[dependency policy](../supply-chain/dependency-policy.md) remains authoritative.

## Prerequisites and decisions

Python 3.11+ standard library and already provided physical Linux tool binaries
are required. No installs, downloads, public registry access or artifact bodies
are permitted. Root coordinates the single PR and reviews the fixture source
before an explicit native invocation in existing GitHub Actions provided Rust.
No workflow change is owned by this subtask. Base: `d688b976b1f3f113bf232af3f16174abacaec0e0`.

## Acceptance criteria

| ID | Input / condition | Observable result | Verification |
| --- | --- | --- | --- |
| AC-1 | Missing, relative, linked, nonphysical or mixed tool paths | Rejected before any native process | Boundary tests |
| AC-2 | Fixed local sparse index | Only bounded fixed config/index JSON is served; no forwarding or credentials | Real loopback boundary tests |
| AC-3 | Artifact, unknown route, foreign Host/absolute URL, CONNECT, excessive requests or request body | Qualification rejected; no archive is served | Boundary tests |
| AC-4 | Explicit native invocation | Fresh HOME/CARGO_HOME, controlled config/environment, deadlines and output bounds; only version probes and generate-lockfile | Source review and future native run |
| AC-5 | Generated lock | Exact fixture names, versions, canonical crates.io sources, checksums and dependency edges; malformed or changed lock rejected | Parser boundary tests and native run |
| AC-6 | Native success/failure | Private inputs unchanged, build marker absent, no registry archives/source/build output, server and workspace removed | Native runner |
| AC-7 | Unit discovery | No native Cargo invocation; mocked outcomes are not counted as native qualification evidence | Boundary discovery |

## Implementation and verification plan

Write this specification, then failing public-boundary tests, then the smallest
fixed fixture runner. `tooling/cargo_metadata_fixture.py --cargo /physical/cargo
--rustc /physical/rustc` is the explicit native entry point. Unit discovery uses
`python3 -m unittest discover -s tooling/tests -p test_cargo_metadata_fixture.py -v`.
Native runs must never be substituted by mocked process outcomes.

The root exact-pins synthetic parent 1.0.0. Fixed index records cover normal,
transitive, build, dev, optional/default-feature and platform-target edges;
leaf 1.0.0 and 1.1.0 records demonstrate a constrained range choice. Source
replacement points crates.io at the loopback sparse index, preserving canonical
lock source identity. Its `dl` points at an always-rejecting local sink. The same
nonforwarding server is the forced proxy; foreign requests fail. No `.crate`
bytes, candidate code, redirects, credentials or public-network fallback exist.
A first-party root build script writes a marker only if unexpectedly executed.

Bounds: 60-second command deadline, 64 KiB native output per command, 64 requests,
16 KiB per fixed response and 128 KiB aggregate response bytes. Loopback uses an
ephemeral unreserved port, excluding cloud reserved port 50002. Errors are bounded
and never echo inherited environment or native output.

Dependencies, migrations and cost: none. Inputs and evidence are synthetic.

## Evidence and review

Actual Red–Green evidence in the isolated worktree:

- After specification and tests, focused discovery failed with
  `ModuleNotFoundError: No module named 'cargo_metadata_fixture'`.
- Additional URI rejection tests then exposed `file:/index/config.json` receiving
  HTTP 200 and a malformed absolute URI causing disconnection. Both now receive
  empty rejection responses and poison qualification.
- `python3 -m unittest discover -s tooling/tests -p test_cargo_metadata_fixture.py -v`
  passes all 6 tests, including real loopback HTTP checks and deliberately mocked
  negative runner outcomes. These mocks never produce success evidence.
- `python3 -m unittest discover -s tooling/tests -p test_native_process.py -v`
  passes all 9 existing process-boundary tests. Owned files pass final-newline
  and trailing-whitespace assertions. No native Cargo invocation was made
  locally: physical Cargo is absent, and actual qualification remains pending
  root source review and CI.

The only owned files are this specification, `tooling/cargo_metadata_fixture.py`
and `tooling/tests/test_cargo_metadata_fixture.py`. No dependencies, workflows,
shared installation gates or real SDK inputs are changed.
The native runner intentionally fails when physical tools are unavailable.
Python boundary success proves fixture/parser rejection behavior, not Cargo's
metadata-only behavior. No real SDK graph or Worker proof is claimed.

The HTTP fixture and forced proxy observe Cargo's configured HTTP requests;
they are not an operating-system network/process sandbox and cannot constrain a
malicious provided executable. Native execution therefore requires reviewed,
trusted provided tool bytes and the existing CI network policy. Output capture
uses the existing `run_captured` post-exit size bound, not a disk quota.

PR: #83, coordinator-owned; human review/merge pending.

## Open questions and findings

Actual provided Cargo sparse-index compatibility and resulting lock shape must
be proved by the explicit native CI run after root source review. An unavailable
network/socket/tool or protocol mismatch fails closed; retain diagnostics and
fix the fixture under review, without acquiring tools/artifacts or a fallback.
