# Tooling

- `sh tooling/verify-bootstrap.sh`: offline E01-M01-01 import acceptance. Checks
  layout, ignore rules and the three hash-bound tool-only TypeScript and Vue manifest pairs.
  Application manifests and persistent dependencies remain blocked. Adapted
  from the supplied pre-commit check for this already initialized repository.
- `python3 tooling/verify-identity.py`: live read-only identity/access gate before
  commits, pushes and GitHub mutations; stop on any failure.
- `python3 -m unittest discover -s tooling/tests -v`: dependency-free tests of
  identity rejection and the independent PR workflow using synthetic API data.
- [Identity setup and limitations](identity.md): local configuration and hooks.

These checks use existing Git, POSIX shell, Python and GitHub CLI. Boundary and
structural checks install no dependency. The explicit TypeScript route below
uses the full gate. Application commands follow later Epic 1 tasks; this
directory does not authorize framework generators.

For a task that needs npm/Cargo dependencies, use the
[locked installation procedure](../docs/supply-chain/locked-installation.md).
`dependency_install.py` is the guarded entry point; native fixture tests exercise
real offline npm/Cargo commands. #21 fixture integration was owner-accepted in
#64. Each real package change
still needs its own complete pre-install packet. Do not substitute direct
package-manager commands.

For a supported dependency-free native Rust library, use the
[native Rust check route](../docs/contributing/native-rust-checks.md).
Local/CI share `python3 tooling/native_rust.py --project PATH`; no toolchain
is downloaded, and missing/unsupported tools or external dependencies block.

For reviewed standalone TypeScript, use the
[native TypeScript check route](../docs/contributing/native-typescript-checks.md).
`python3 tooling/native_typescript.py --project PATH` repeats fresh compiler
proof before offline materialization and execution. Missing proof/tools block;
no global compiler or cache bypass. For Vue SFC checks, use the route below. Application setup remains outside this task.

For publishable files and exact locked package security metadata, use
`python3 tooling/security_review.py --project . --npm-runtime-caret --npm-runtime-peers` after reviewing/staging intended
tracked changes. The [procedure](../docs/supply-chain/security-review.md) defines
known-shape coverage, index binding, advisory/hook blockers and exception limits.
The TS CLI/explicit fixture batch and CI use this fresh preflight. CI also runs
weekly; no scanner dependency or separate reporting service is installed.

For the fixed dependency-only Vue compiler graph, use the
[Vue materialization route](../docs/contributing/vue-compiler-toolchain.md).
It performs fresh whole-repository security review and the full install gate.
It does not load package code or replace the remaining Vue/SFC quality checks.

For reviewed Vue SFCs, use the [official Vue check route](../docs/contributing/native-vue-checks.md):
`python3 tooling/native_vue.py --project PATH`. It combines formatting, AST lint,
strict official Vue script/template/props/events checking and separate native
pure-logic tests. Every public call repeats the fixed graph's full fresh gate.
The bounded disabled-hook decision expires on 2026-12-24T13:33:20Z; there is no
automatic renewal or saved-report bypass. No application is scaffolded or run.

For basic import/crate boundaries and nonblocking duplication/size signals, use
`python3 tooling/architecture.py --project .`. Read the
[architecture routine](../docs/contributing/architecture-checks.md) for supported
resolution, co-located classification/roles and explicit coverage limits.
No initialized application source is reported as not applicable, not validated.

For immutable PR dependency changes, run `python3 tooling/dependency_changes.py
--project . --base FULL_BASE_SHA --head FULL_HEAD_SHA`. Read the
[target/lock procedure](../docs/supply-chain/target-lock-governance.md) for
input scope, strict failures and the deferred real Worker build proof.

Worker proof in progress: `python3 tooling/worker_preflight.py --rust-bin
/physical/toolchain/bin` reads existing cargo/rustc and wasm32 target file hashes
without starting a process or installing missing targets. A successful observation
is not tool qualification, ABI compatibility or Worker build/runtime proof. See
[the active specification](../docs/specifications/worker-proof.md). Missing inputs
block; do not run a build helper that repairs them by downloading packages.

`python3 tooling/rust_component.py` reviews only the fixed official Rust1.100.1
WASM standard-library gzip component. Fresh literal-bound release/manifest/age
checks precede artifact acquisition, then exact bytes precede bounded in-memory
inventory. It cannot extract/install files, start tools or authorize a build.
See [evidence and open boundaries](../docs/supply-chain/rust-std-component-review.md).

For explicit read-only Cargo candidate research,
`python3 tooling/cargo_sparse_metadata.py worker 0.9.0` correlates canonical
sparse-index/API metadata, including v2 features, ranges and target/build/dev
declarations. It never resolves a graph, invokes Cargo or grants package install
authority. See [the bounded specification](../docs/specifications/cargo-sparse-metadata.md).
