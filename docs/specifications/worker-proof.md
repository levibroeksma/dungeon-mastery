# Local Rust Worker proof

Task #25 / E01-M05-02. Investigation started; no package, build or runtime
approval has been granted. Direct predecessor #82, branch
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
