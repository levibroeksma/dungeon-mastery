# Fixed private Rust WASM qualification probe

Planned bounded internal #25 profile, draft #83. Specification only: no target
materializer, compiler/linker invocation or installation permission is implemented
by this document. It consumes the preceding metadata/finding evidence as inputs
to a future fresh gate, never as saved JSON approval. The actual Worker adapter,
SDK build, runtime and issue acceptance criteria remain separate.

## Goal and exact scope

Qualify the already provided Rust1.100.1 compiler and measured host rust-lld for
first-party wasm32-unknown-unknown compilation/linking using one official
rust-std1.100.1 component in a disposable private sysroot. Compile the real pure
health core plus a fixed first-party export probe; do not add SDK dependencies,
Cargo installation, rustup, nightly, installer scripts, optimization wrappers or
a Worker substitute. The export probe is not an HTTP endpoint or Worker runtime.

Provided-platform tool trust is explicit and scoped: physical files must match
the existing compiler hash and newly observed linker hash before any operation.
The measurements are not independent distribution authentication or complete
implicit-library attestation. This probe qualifies a concrete provided-tool
operation, not arbitrary binaries or general package execution.

## Required gate before target materialization

All conditions must pass afresh inside the one public operation, before any
private target files are written:

1. Exact physical tool paths/bytes, supported Linux host and full compiler commit
   match the reviewed profile; no wrappers, symlinks or user-selected commands.
2. The six std findings and their stable/channel/target conditions are evaluated
   against unchanged reviewed official source records. Changed, missing,
   malformed, truncated or unavailable source blocks; an unchanged source is not
   proof of absence of unknown flaws or semantic review of every lexical match.
3. Canonical release identity, publication instant with actual UTC age>=48h,
   full manifest literal hash, exact version/target/compiler commit and the
   standalone component declaration match the existing component review.
4. Only then acquire the one canonical fixed archive. Verify its literal bytes
   before bounded parsing; validate complete installer inventory, every selected
   library path/type/hash, component/version/commit, no links/traversal/extra
   files and bounded expansion. Run no installer or package script.
5. Recheck source freshness, clocks, tools and frozen first-party inputs before
   writing the validated library bytes under a newly created private sysroot.

This is one fixed component with its complete bundled inventory, not a blanket
approval of crates.io dependencies or another distribution/target. A missing
required condition means no materialization; there is no skip/allow/report-input
flag, stale cache fallback or caller-supplied permit. The read-only component
reader keeps its existing public behavior and cannot become an installer bypass.

## Fixed execution and output envelope

After the full gate, write only the selected target libraries under the fresh
private root. Never modify the provided sysroot. Use direct fixed rustc argument
lists with explicit target, edition, private sysroot, measured linker and output
paths; no Cargo dependency resolution, wrappers or inherited flags/credentials.
Keep the provided host environment trust and process/output limitations explicit;
a sanitized environment or proxy is not an OS sandbox.

First prove a fixed invalid first-party source fails compilation, then compile
the frozen real pure core and a fixed cdylib export calling its public health
function. Validate the linked output's WASM header/version, nonempty bounded
bytes and hashes. Record exact arguments/input/tool/component/source hashes,
stages, UTC times and cleanup result. Do not claim runtime behavior from the
WASM header or compilation alone. Recheck tools and provided-target state;
remove private sources/libraries/output on success or failure.

## Assertions before implementation and native proof

| Changed or failing condition | Required outcome |
| --- | --- |
| Unknown/changed/linked tool, wrong compiler commit or unsupported host | Reject before source/archive acquisition or execution |
| Known affected/unresolved std condition, changed source, unavailable source | Reject independently of age/hash; no materialization |
| Publication47h59m, invalid/future time, wrong release/manifest | Reject before artifact acquisition |
| Changed archive bytes, undeclared member, traversal/link or oversized content | Reject before target writes |
| Foreign/existing output root, changed core input or unsupported target | Reject; no provided sysroot mutation |
| Expected invalid source unexpectedly compiles | Withhold qualification |
| Positive compile/link fails, output is not bounded WASM, tools drift | Withhold qualification and remove private files |
| Probe succeeds | Only fixed private first-party WASM compile/link evidence; no SDK/runtime or full #25 approval |

Public-boundary tests must first fail with the implementation absent. Parser and
mocked negative fixtures cannot replace actual provided-tool CI; explicit native
CI is required after source review and fresh repository security checks. Keep
the existing Worker-target blocker until the actual Worker build/runtime profile
replaces it with at least equivalent fail-closed evidence, not to obtain green CI.
