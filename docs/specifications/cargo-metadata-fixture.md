# Cargo metadata-only disposable qualification

Status: boundary fixture and actual provided-Cargo qualification pass; whole #25 remains draft.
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
The coordinator integrates its explicit CI step in the existing dependency job.
Implementation base: `d688b976b1f3f113bf232af3f16174abacaec0e0`.

## Acceptance criteria

| ID | Input / condition | Observable result | Verification |
| --- | --- | --- | --- |
| AC-1 | Missing, relative, linked, nonphysical or mixed tool paths | Rejected before any native process | Boundary tests |
| AC-2 | Fixed local sparse index | Only bounded fixed config/index JSON is served; no forwarding or credentials | Real loopback boundary tests |
| AC-3 | Artifact, unknown route, foreign Host/absolute URL, CONNECT, excessive requests or request body | Qualification rejected; no archive is served | Boundary tests |
| AC-4 | Explicit native invocation | Fresh HOME/CARGO_HOME, controlled config/environment, deadlines and output bounds; only version probes and generate-lockfile | Source review and actual CI run below |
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

The isolated agent owned this specification, `tooling/cargo_metadata_fixture.py`
and its test file. The coordinator reviewed those files and added the explicit
CI step after fresh repository security review, before the unchanged missing-target
guard. No dependencies, shared installation gates or real SDK inputs are changed.
The native runner intentionally fails when physical tools are unavailable.
Python boundary success proves fixture/parser rejection behavior, not Cargo's
metadata-only behavior. No real SDK graph or Worker proof is claimed.

The HTTP fixture and forced proxy observe Cargo's configured HTTP requests;
they are not an operating-system network/process sandbox and cannot constrain a
malicious provided executable. Native execution therefore requires reviewed,
trusted provided tool bytes and the existing CI network policy. Output capture
uses the existing `run_captured` post-exit size bound, not a disk quota.

PR: #83, coordinator-owned; human review/merge pending.

Actual [CI run 50612578473](https://github.com/levibroeksma/dungeon-mastery/actions/runs/50612578473),
job156172055857, head `ddfb5862d46aada659eda4978d885133b7d1bd40`,
passed all380 boundary tests, fresh repository security review and this native
qualification at2026-12-20T10:20:38.9247898Z. Observed versions:
Cargo1.100.1(3acc79c0c2026-11-05), rustc1.100.1(20ddd01712026-11-25).
Seven HTTP requests served1742 metadata bytes; zero artifact requests, no build
marker, and the exact seven-package graph passed. Lock SHA-256:
`225aca4f441a1acc1e76e626192b4d46e5338b8fcecd5d854bc4f32cc9ee15b9`.
Tool hashes before/after the operation:

- cargo: `f5feea24962b670205ff7e8d9d465e4a2444f8e5b741beb063d3060d09c40f7f`
- rustc: `4b5fa0c9e8728ad557ac46724cfeee63b8e5849dd3c3e93f9f21ff32967730df`

An independent source reviewer reran the six Python fixture tests and found no
blocker for this narrow role; the reviewer did not run native Cargo. The job
subsequently failed at the existing missing-WASM-target guard; later package and
native stages were skipped. This is partial evidence, never a green whole PR.

## Open questions and findings

The actual operation proves this synthetic graph and these tool bytes only.
Real SDK metadata resolution needs its own bounded source/graph profile; package
acquisition, advisory review, installation and Worker build/runtime remain open.
An unavailable network/socket/tool or protocol mismatch fails closed; retain
diagnostics without acquiring tools/artifacts or a fallback.

## Separate recent-index filtering qualification

The original `qualify` and CLI remain the unfiltered leaf1.1.0 case. A separate
fixed `qualify_age_filtered` case uses first-party49h/1h timestamp hints, serves
only leaf1.0.0 and requires actual Cargo to choose exactly that compatible older
version, with the same no-artifact/output invariants. The SDK observer requires
this specific profile/leaf/exclusion result before its new selection mode. Unit
coverage preserves the original default contract and rejects unknown tools;
actual filtered native proof remains pending explicit CI. This is a synthetic
selection proof, never real package publication or installation clearance.

The filtered native case is now actually observed in run50647611115,
job156281658062/head5039b55b7e3efe034701ed8d201ab61cd2790c26. Its fixed
leaf1.0.0/excluded1.1.0 result and lock SHA-256
`fe8e5913e86baf3264c5bd257c936cd82d950d4c5e5cb1ec629ab0f467639746`
appear in the bounded SDK lock-only progress report. UTC second/literal-Z hints
match fresh canonical index observations; earlier fractional/+00:00 hints led
to native exit, without a parsed raw diagnostic. The original unfiltered case
still passes separately. See the SDK observation specification for the full
81-record metadata result and the subsequent missing-target failure. No
qualification here grants real package execution or installation permission.
