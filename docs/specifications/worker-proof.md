# Local Rust Worker proof

Task #25 / E01-M05-02 remains draft. Native pure-core checks and the
[fixed private first-party WASM probe](private-rust-wasm-probe.md#actual-native-qualification)
have actual CI evidence. Official SDK build, bindings, local Worker runtime and
whole-task acceptance remain open. Historical starting predecessor #82, branch
feat/e01-target-lock-governance, head 679a78681d2fcdd96075d8cfef18200791f6c0a8.
Root main dfe819c41e7e114975b07c2653b223ad4613d592. Full actual #82 CI 50547391941
passed before this worktree was created. A resulting child targets that concrete
predecessor and remains draft until human merge, actual retarget, freshness,
child-only diff and new real CI are proven.

## Outcome and boundaries

Implement the approved minimal local health endpoint in the real Rust Worker
adapter, a separately testable pure use case, actual WASM build and local Worker
runtime smoke. Motivate the API choice against Axum/a simpler Worker router using
actual target feasibility, dependency graph and maintenance costs. No public
deployment, cloud resource, new permanent database or product feature.

Follow root and affected apps/api/crates AGENTS chains, backend ADR 0002, accepted
environment design #67, dependency policy and #22 target/lock handoff. #24's
missing provider account facts block remote resources; independent local proof
may continue. Keep provider types outside pure contracts. Do not create a mock
Python service or host-only Rust substitute and label it Worker validation.

## Observations, not package selection

On 2026-12-19, canonical crates.io metadata returned candidate worker 0.9.0,
published 2026-11-11T23:44:05.241001Z, not yanked, repository
https://github.com/cloudflare/workers-rs. Its feature map includes optional axum,
http, d1, queue, experimental_tokio and timezone. Candidate axum 0.8.9 was
published 2026-04-14T07:55:20.258398Z, not yanked, repository
https://github.com/tokio-rs/axum. Axum defaults select tokio/http1/form/json and
other features. These metadata observations cover neither complete graphs nor
artifact bytes/execution, target compatibility, vulnerability review or approval.
No latest-version choice is installed or pinned by this document.

The current gate rejects Cargo feature/target/workspace selections and nonexact
transitive requirements. Physical Cargo/rustc and PostgreSQL are absent in this
local environment; Chromium exists. CI previously proved its provided physical
Rust toolchain, not an installed WASM target or Worker runtime. Do not run rustup,
package install, scaffolding, container pull or target download to discover proof.

## Next actions and observable evidence

1. Read exact canonical Worker build/runtime requirements and complete candidate
   metadata without executing downloaded code. Inventory target/tool/runtime
   availability and graph/feature semantics the gate cannot yet authenticate.
2. Specify the smallest supported profile and meaningful negative fixtures before
   changing gate admission. Review exact direct/transitive provenance, age ≥48h,
   declarations, bytes and executable capabilities before acquisition/execution.
3. Only after the full gate and source-role review permit it, build the real target
   offline/frozen/locked with sanitized environment and before/after integrity
   checks. Prove build failure and unavailable-target failure, not a host substitute.
4. Exercise the same local health endpoint in the actual Worker runtime; pure
   native tests remain independently runnable. Record commands, negative cases,
   target/runtime/tool hashes and limits in one coherent task PR. Never mark
   #22/#25 actual build/runtime criteria complete from metadata alone.

Canonical dependency metadata also confirms nonexact runtime requirements and
explicit features, including chrono with default features disabled and wasmbind,
serde derive, web-sys browser bindings, and Worker macros/sys feature forwarding.
This is not a complete selected target graph. The existing exact-only Cargo
registry path must continue rejecting it until the actual profile is specified
and tested. The #22 Worker-presence blocker must only be replaced alongside that
real build profile, not removed just to obtain green application-manifest CI.

## Release-pinned build constraints

Read-only source review pins workers-rs v0.9.0 to
fcc2fae203cf6d3f9f1e074713772cfafc9793e5. Its workspace requires Rust 1.91;
templates/hello-world/src/lib.rs demonstrates the direct fetch handler. The
blueprint explicitly selects official Rust Workers SDK and Wrangler. Prefer
that handler over Axum for this endpoint; an SDK-free JS/WASM bridge would need
an owner stack adjustment and is not selected.

worker-build/src/build/target.rs can install a missing WASM target with rustup;
its panic-unwind route can install nightly/rust-src. worker-build/src/binary.rs
can download a missing bindgen/optimization binary even after an invalid override.
The template wrangler command itself runs cargo install. Do not execute those
commands unchanged. No environment override is an adequate download boundary.

The first implementation slice is a read-only physical-toolchain observation:
`tooling/worker_preflight.py --rust-bin PHYSICAL_TOOLCHAIN_BIN`. It starts no
processes and does not fetch, install, compile or qualify a compiler/SDK/runtime.
It requires regular physical cargo/rustc files and the existing SDK target's
core/alloc/std/compiler_builtins libraries before reporting target files present.
Missing files and linked files/directories, including symlink shims, fail.
Regular scripts or hardlinked shims are not identified by this observation;
executable identity remains unqualified. No build startup is implemented.
Hashes bind only those observed files; complete compiler dependencies, SDK and
Wrangler/workerd still require separate proof. CI runs the same command against
its already-provided physical toolchain. A failed preflight is a useful blocker,
not permission to download the missing target. This task remains draft until all
build, native-core and actual local Worker-runtime criteria are proven.

These filesystem observations are not an atomic execution snapshot or reusable
build permit. A later execution boundary must independently qualify its exact
tools, target, packages and inputs and check their integrity around execution.

Source review: [release manifest](https://github.com/cloudflare/workers-rs/blob/fcc2fae203cf6d3f9f1e074713772cfafc9793e5/Cargo.toml),
[target helper](https://github.com/cloudflare/workers-rs/blob/fcc2fae203cf6d3f9f1e074713772cfafc9793e5/worker-build/src/build/target.rs),
[binary lookup](https://github.com/cloudflare/workers-rs/blob/fcc2fae203cf6d3f9f1e074713772cfafc9793e5/worker-build/src/binary.rs).

## Missing target: fixed read-only component review

CI at #83 head5ca5b66 proved its WASM target directory absent before acquisition.
The prior actual native log identifies provided rustc1.100.1(20ddd01712026-11-25).
A fixed `rust_component.py` review will examine only the matching official
rust-std1.100.1 wasm32-unknown-unknown component. It cannot install it, execute
installer scripts, modify a sysroot or authorize a later build.

Before artifact acquisition, require fresh strict canonical HTTPS responses for
Rust's exact GitHub release and official version manifest, the literal release ID,
publication instant, target, release/compiler string and manifest SHA-256.
Apply the existing explicit UTC publication check (at least48elapsedhours).
A date-only manifest field is not substituted for a publication instant.
The exact gzip artifact URL/SHA-256 must match both reviewed literals and manifest.
No current hash is calculated and silently treated as approved policy.

After that metadata boundary, acquire bounded artifact bytes for read-only review,
check their exact literal hash before decompression, then inventory bounded regular
archive members without extracting or running them. Reject links, duplicates,
traversal, unknown selected data forms and unsupported component lists. Inspect
installer metadata and selected library-file declarations for a complete internal
inventory. The compiled standard-library component is not a crates.io dependency
graph: its release component and bundled files require separate proof. No claim
of a supported complete profile is made until real archive layout and dependencies
have been reviewed. Target content, execution/advisory findings and actual private
materialization/build remain open; age/source/hash alone never mean safe.

Synthetic fixtures test metadata drift, missing/young/future publication, source
substitution, altered archive bytes and unsafe/incomplete archive content. These
fixtures grant no real component approval. No real artifact may be fetched until
metadata checks pass; no installation path is introduced by this review slice.

The first real xz read matched its reviewed SHA-256 but exceeded the128MiB
decoder memory cap. Nothing was extracted or installed. The fixed profile now
selects the separately hashed official gzip variant from the same literal-bound
manifest, with a bounded256MiB decompressed output and gzip's bounded window.
It does not increase the xz limit or accept a downloaded hash as new policy.

The fixed gzip read-only route subsequently passed on2026-12-20T04:21:37.073124Z:
54 library files, 104,294,400 decompressed bytes, exact component file inventory,
no filesystem extraction or execution. See the
[bounded evidence and remaining limits](../supply-chain/rust-std-component-review.md).
Ten new focused cases and373 full local boundary tests pass. The executable
still reports `read-only-component-inventory-not-install-approval`; this result
does not remove the existing missing-target CI blocker or complete #25.

Archive version and complete Rust commit are now explicit content bindings:
`1.100.1 (20ddd0171 2026-11-25)` and
`20ddd01716a87c0fcf06ae4752d85a4abc15bcdf`, plus exact commit-info fields.
Three changed-field cases were Red before the check. Eleven focused component
tests now pass; this still does not qualify any installed compiler or allow a
sysroot write. Advisory coverage and actual build/runtime proof remain open.

## Dependency-free native health use case

Activate only `crates/domain` as the first real, single-package Cargo workspace.
The outer Worker joins the planned root workspace when its SDK profile is proven;
no second independent application workspace or empty rules crate is introduced.
The exact manifest has only package name/version/edition2021; its lock has only
that first-party package, no registry/path/build/dev dependencies or features.
The bootstrap allowlist binds these two files by literal SHA-256. Any dependency
or manifest/lock change requires revisiting that binding and the full gate.

Specify the public pure contract before implementation: `health_check()` returns
`HealthStatus::Healthy`. This is process liveness, with no I/O, configuration,
clock, HTTP/provider types, database probe or readiness promise. The later outer
adapter maps that typed result to its health response; it does not duplicate
the use case. No product domain logic or speculative port is added.

The public integration test must first fail with the API absent in actual native
CI, then pass after the minimal implementation. Use the existing reviewed
`python3 tooling/native_rust.py --project crates/domain` boundary with provided
physical tools: private frozen copy, offline/frozen/locked fmt, clippy, native
test and doctest; no installation or registry resolution. Run it after fresh
repository security review and before the unrelated WASM-target guard so this
acceptance evidence is independently observable. Python shape checks and a local
missing-tool error are not substitutes for actual native results.

Acceptance assertions: no external lock inventory; architecture role `core`
without forbidden dependencies; public contract test; all native stages pass;
original source/lock unchanged. Worker/WASM/runtime and whole #25 remain open.

Actual native Red: [run50613154988](https://github.com/levibroeksma/dungeon-mastery/actions/runs/50613154988),
job156173863704, head`4ad3be3352cfd39e3b51ace5eb589b36753aae9f`,
passed380 Python boundaries, fresh repository review, synthetic Cargo qualification
and native format, then failed at the clippy/compilation stage with the public API
absent (`BLOCKED: Rust check failed: clippy`). Only the typed enum and pure function
are added for Green; the existing public assertion is unchanged. The native runner
suppresses compiler output by policy, so no raw diagnostic or extra test-count
claim is made. Green evidence follows in the live PR after actual CI verification.

Read-only review found the initial package/lock/core role and existing native
profile consistent with ADR0002. The later root workspace must absorb this same
package and consolidate its lock; do not retain a second application workspace.
The bootstrap binding passed with fixed inputs and rejected either changed file
in a disposable copy. Current architecture inspection owns one manifest/two Rust
source files and reports no findings; this is direct-declaration/source-size
coverage, not Rust semantic or transitive-package analysis.

## Post-parent merge and candidate source preparation

The owner merged #82 into main as`d4b7fd65fdced9e807e7cd1741d60c5337e477e0`
on2026-12-20T10:58:55Z. GitHub actually retargeted #83 to main and removed the
parent work head. Existing signed branch-update commit
`af2a45423b9345ce988d97c8a1981e92107743e9` incorporates that main revision;
its author is the verified project identity, committer web-flow and signature
verified. The coordinator fast-forwarded the clean owned worktree; no rewritten
child history, duplicate implementation or autonomous merge was needed. #83
remains draft because its actual Worker/target/runtime criteria are unfinished.

The [candidate metadata reader](cargo-sparse-metadata.md) now correlates one
canonical index record and exact API version/dependencies, retaining range, v2
feature and target declarations. Its real worker0.9.0 lookup is source evidence
only; the complete SDK graph and actual execution profile remain unsupported.
The [Rust advisory scope review](../supply-chain/rust-toolchain-advisory-scope.md)
records current official source bindings and namespace/platform caveats without
pretending that the finite research inventory establishes advisory clearance.
