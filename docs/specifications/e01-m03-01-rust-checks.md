# E01-M03-01 — Native Rust check route

Status: Implemented proposal; owner review/merge pending. Partial
[#15](https://github.com/levibroeksma/dungeon-mastery/issues/15), not full task
acceptance. Prerequisites #6 and #21 are owner-accepted. Base main `711c3f8a`
includes owner merge #65. Identity and [development workflow](../contributing/development-workflow.md)
remain mandatory; no product features or tool installation.

## Goal and bounded criteria

Provide one local/CI command that checks a reviewed, dependency-free native Rust
library without downloading tools/dependencies or changing original inputs.
No persistent project manifest/crate is introduced merely to exercise the route.

| Criterion | Input/condition | Observable outcome |
| --- | --- | --- |
| RUST-CHECK-1 | Supported Rust 2021 library, no external Cargo entries | Copy bounded manifest/lock/Rust sources; run format, Clippy with warnings denied, all-target tests and doctests using the same fixed local/CI routine |
| RUST-CHECK-2 | Dependency, missing lock, source link, configuration override, mixed/missing tools or rustup shim | Reject before any native process; no install, resolver or implicit download fallback |
| RUST-CHECK-3 | Bad formatting, valid-syntax type error, lint warning, failing test or failing doctest | Actual corresponding native stage returns failure; whole command exits nonzero |
| RUST-CHECK-4 | Commands run or fail | Original source/lock stays unchanged; Cargo output goes to a private disposable snapshot; report hashes source/tool binaries and observed versions on success |
| RUST-CHECK-5 | Compiler absent locally | Boundary regressions still run without it; native fixture explicitly fails, never skips green. CI must demonstrate the real positive and negative cases using preinstalled physical tools |

## Profile and controls

Only a Linux single-library package with Rust edition 2021 and the existing exact
Cargo graph reader is supported. Reject external entries, workspace/source/feature
options, build scripts and custom Cargo/rustfmt/toolchain configuration. Every
regular `.rs` file under src/tests/examples/benches enters the snapshot, including
autodetected targets. Links or other assets there reject; extensions need their
own tests. Inputs are at most 2 MiB each, 128 files and 8 MiB total.

Require preinstalled physical Cargo, rustc, rustfmt, rustdoc, cargo-fmt,
cargo-clippy and clippy-driver in one directory. Do not invoke rustup or install
missing components. Copy only supported inputs into a private work directory;
reject ancestor Cargo configuration/workspace discovery. Use private HOME and
CARGO_HOME, offline Cargo, explicit compiler/formatter paths and a rebuilt env
without inherited credentials, flags or compiler wrappers. Never reuse an old
check report as approval for changed source/tool input.

The tests execute reviewed first-party Rust code. This is not a sandbox for
untrusted source or authorization to compile third-party dependencies. #21's
materialization mode remains distinct; a future third-party build profile needs
its own full pre-install/execution proof. Native command output is buffered
privately on disk, rejected above 2 MiB after exit and not echoed; command timeout
is 120 seconds. Fingerprints/versions are observations, not publisher provenance.

## Evidence and remaining scope

Public-boundary tests initially failed with a missing module. Meaningful native
fixtures cover success and the five failure stages above; negatives must fail
in the expected stage rather than from a missing tool. See PR evidence for actual
commands/current-head CI and independent review. No Rust installation is claimed
when only Python boundary tests pass.

Strict TypeScript/Vue checks, actual application/domain setup, third-party builds,
WASM/Worker targets and full #15 acceptance remain separate work. The bootstrap
still rejects persistent package setup. No packages, infrastructure, deployment,
data migration or flags are added. Normal PR base is main; owner alone merges.
