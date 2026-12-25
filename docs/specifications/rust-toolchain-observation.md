# Provided Rust toolchain observation

Internal #25 / draft #83, base ca2bf07. This observes existing trusted provided
Linux Cargo/rustc bytes and fixed self-reported metadata. It installs, downloads,
compiles and repairs nothing. It is not ABI, implicit-library provenance,
security clearance, a process sandbox or general package-build permission.

## Fixed boundary

`observe(cargo,rustc)` and the explicit physical-path CLI first verify Linux,
physical same-directory ELF tools and the existing literal Cargo/rustc hashes.
Unknown tools reject before native processes. Only cargo --version --verbose,
rustc --version --verbose and rustc --print=sysroot are invoked, in a fresh empty
private project/HOME/CARGO_HOME with a clean allowlisted environment. Ancestor
Cargo configuration, unexpected files/outputs and changed tools reject. Each
command has a30-second deadline and16KiB post-exit capture cap; this is not a
hard aggregate timeout or disk quota. Native/provider error text never escapes.

Strict ASCII known-field/unique-key records must match1.100.1, the recorded
Cargo commit prefix/date and full Rust commit/date, and x86_64-unknown-linux-gnu.
Library fields are explicitly self-reported or unknown, never attestation. The
OS description is validated but omitted. The printed sysroot must equal the
physical tool-directory parent. Observe only the fixed host rust-lld path:
missing/linked/nonphysical inputs are unsupported observations, never repair or
execution. A physical executable ELF up to256MiB is stream-hashed before/after;
no literal linker hash is invented. Target-directory presence is only a boolean.

## Assertions and verification

Specification precedes failing public parser/observer tests. Discovery starts no
native/provider operation: parser positives are data fixtures, deliberately
mocked negative runner cases are not native proof. Cover unknown tools before
process, schemas/duplicates/control bytes/identity/channel/host, omitted library
data, suppressed OS value, foreign sysroot, unexpected outputs/configuration and
tool drift. Positive native evidence requires coordinator source review and CI.
No HTTP client, artifact reader, SDK workspace, install or compile route exists.

## Boundary evidence before native observation

The first focused test run was actual missing-module Red before implementation.
Six cases now pass, including malformed identities/schemas/control characters,
missing library details, OS omission, real ancestor-config files, oversized and
linked linker paths, unknown tools before process and simulated negative runner
outcomes. A synthetic Cargo hash initially had42 characters and was corrected
to the specified40-character fixture; the parser was not relaxed. No native
process/provider/artifact ran. Actual provided-tool output compatibility and
linker metadata remain pending coordinator review and CI.

The final checked_at is the real UTC observation time, not an age or reuse
permit. Target-directory presence and linker file hashes are point observations
and before/after comparisons, not an atomic sysroot snapshot. They do not attest
implicit shared libraries or prohibit all concurrent host filesystem changes.

A further negative runner subcase reproduced a tool path becoming a same-byte
symlink after the probes. It was Red before repeating physical-file validation
ahead of final tool hashes; Green afterward. Hash equality alone is not used to
ignore a changed path topology.

Coordinator review required nonopaque failures without raw diagnostic text. An
actual Red case injecting a synthetic native error first lacked the fixed Cargo
self-report stage. The observer now wraps failures with only literal stage labels
(provided tools, each self-report, sysroot, private outputs, tool drift, linker
drift); the same case is Green and synthetic raw error text remains suppressed.
Direct parser failures remain fixed, without supplied-record text.


## Actual provided-tool observation

[Run50694894771](https://github.com/levibroeksma/dungeon-mastery/actions/runs/50694894771),
job156430350256/head d9fdda67e698789bf60b8aa2782099de67e4f32b, passed418
Python tests, fresh security review, original qualification, native core and
this explicit observation at2026-12-20T23:30:25.097360Z. The three fixed native
commands completed without private files/outputs; physical tool hashes matched
before/after. This is actual CLI evidence, not a parser fixture or mocked run.

| Observed item | Result |
| --- | --- |
| Cargo self-report | 1.100.1, commit3acc79c0c841844675bc53a605922dbfc441e750, date2026-11-05 |
| Rustc self-report | 1.100.1, commit20ddd01716a87c0fcf06ae4752d85a4abc15bcdf, date2026-11-25 |
| Host | x86_64-unknown-linux-gnu |
| LLVM self-report | 23.1.5 |
| Cargo libgit2 self-report | 1.9.6 (sys:0.21.0 vendored) |
| Cargo libcurl self-report | 8.21.0-DEV (sys:0.4.90+curl-8.21.0 vendored ssl:OpenSSL/3.6.3) |
| Cargo SSL self-report | OpenSSL3.6.3,9Jun2026 |
| Fixed rust-lld file | Physical executable ELF,11880816 bytes; not executed |
| WASM target directory | Absent; no repair or installation |

The observed linker SHA-256 is
`120244daa0405182e67b8057e49b553695f9f44f9aff09e885d82c305e32ff61`.
It is a measured file identity, not an independently authenticated distribution
artifact or permission to execute it. Library metadata remains self-reported,
not complete linkage/provenance or advisory clearance. Sysroot equality to the
physical tool-directory parent was checked; the OS description was omitted.

The same run then passed the existing default SDK and private workspace metadata
observations and failed the unchanged missing-WASM-target guard at23:31:18Z.
Later steps were skipped. Identity50694894869 and IDregistry50694894795 passed;
whole CI remains red and #25 stays draft. Compiler/linker ABI qualification,
component materialization and actual Worker build/runtime remain unproven.
