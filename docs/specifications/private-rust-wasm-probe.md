# Fixed private Rust WASM qualification probe

Bounded internal #25 profile, draft #83. The public `qualify(cargo, rustc)`
operation and CLI accept only physical `--cargo` and `--rustc` paths. No saved
report, clock, URL, output-root, keep, skip or permit override exists. Every
invocation repeats the entire gate; a preceding report is never authorization.
The actual Worker adapter, SDK build, runtime and issue acceptance criteria
remain separate.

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
| Unknown/changed/linked tool, wrong compiler commit or unsupported host | Reject before source/archive acquisition or compile/link execution; only fixed qualified metadata commands precede report validation |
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


## Concrete admission and execution bindings

The first operation checks physical same-bin Cargo/rustc ELF files against the
existing literal tool hashes, before observation, source lookup or any process.
Fresh provided-tool observation must bind Rust1.100.1/full commit
`20ddd01716a87c0fcf06ae4752d85a4abc15bcdf`, LLVM23.1.5 and
`x86_64-unknown-linux-gnu`. The only linker is the physical executable at
`lib/rustlib/x86_64-unknown-linux-gnu/bin/rust-lld` below that sysroot:
11880816 bytes, SHA256
`120244daa0405182e67b8057e49b553695f9f44f9aff09e885d82c305e32ff61`.
The provided WASM target must be absent before and after this initial profile;
present or linked target paths reject without repair or modification.

The actual domain Cargo.toml and lib.rs bytes must respectively match SHA256
`ed166c8f7366920550e1ba32af0ece99395e809571edbab0ef0a90949fb5c284` and
`29bc3b4bc70218b4b08a6d2c2a42fd68b96c288a3568ef2cea12f15320bb7c9a`.
Fresh six-finding reports must contain exactly the reviewed IDs, stable1.100.1
WASM classifications, official source identities and bounded current invocation
timestamps. Repeat that source review after archive validation and before target
writes; recheck metadata age, tool/linker/target and actual core bytes then too.
The fixed authenticated archive must contain exactly54 selected libraries.
Only validated selected bytes enter a new0700 TemporaryDirectory, below
`lib/rustlib/wasm32-unknown-unknown/lib`; no inert overlay is materialized.

The fixed negative source uses compile_error and must produce a native **exit**
failure. Timeout/unavailable/output rejection or unexpected success never counts
as negative proof. Then compile the actual core as dungeon_mastery_domain rlib
and a fixed cdylib export mapping health_check/Healthy to u32 200. Every direct
rustc argument list specifies target, edition2021, private sysroot, absolute
measured linker, panic=abort, debuginfo=0 and private output. No shell is used.
Allowlisted environment variables select fresh private HOME, TMPDIR, CARGO_HOME
and target paths and exclude credentials, wrappers and inherited compiler flags.

Admission/execution has a monotonic300-second budget, checked between all stages
and before writing; each native process has at most30 seconds and a16KiB capture
limit. Existing metadata/archive/member/expansion limits remain unchanged. This
is not a hard network/process sandbox: source socket timeouts are per operation,
and native output is checked after exit by the existing capture helper. The
budget cannot interrupt a currently blocked provider call. WASM output must be a
physical regular file, at most16MiB and larger than the eight-byte version1 header;
report its SHA256, exact commands and frozen input/component/source bindings.
Success is returned only after final input/tool/linker/target drift checks and
private cleanup. Fixed stage labels suppress raw provider/compiler diagnostics.
All exceptional paths clean the disposable private tree; no success report can
stand for Worker SDK compilation, runtime behavior or complete issue25 acceptance.


## Implementation fixture evidence and pending native proof

The public-boundary test was actually Red with ModuleNotFoundError while
private_rust_wasm was absent. The focused suite now has13 passing tests: synthetic
archive parser/writer checks and deliberately mocked negative orchestration only.
No test returns successful whole-operation qualification. Actual metadata fixture
checks prove47h59 rejects before artifact acquisition and48h reaches acquisition,
where deliberately wrong bytes still reject before writing. Changed source,
finding, tool/core bindings, checksum/inventory and repeated-source failures
withhold target writes. Unexpected negative success, unavailable/output failure,
positive compile/link failure, malformed WASM and final drift all clean private
synthetic data. No actual provider, component download or compiler was invoked.

A malformed nested Rust version record reproduced an escaping AttributeError
before the dict guard; the same negative case is now Green. Another actual Red
case made classifier and report agree on an unresolved finding and showed three
mocked component reads; explicit six IDs plus addressed/not-applicable statuses
now block before the first read. HTTP transport failure is covered by a fixed
component-metadata stage without raw exception text. The original read-only
component's11 regression tests retain their public result and rejection behavior.
One shared bounded parser now returns private selected byte data for this caller;
its public inventory reader still never writes or authorizes installation.

Coordinator review identified that the existing native capture helper checked
nonzero exit before output limits/UTF-8 validation. The coordinator owns the
separate test-first correction: oversized and malformed failed-process captures
must not become reason=exit negative proof. This probe strictly requires exit
and depends on that correction in the combined reviewed change. Its isolated
mocked negatives are not evidence that actual compiler output or native linking
has passed. Fresh repository security review, combined regression checks,
coordinator source review and explicit native CI remain necessary before real
operation or any native-success claim. The existing Worker-target blocker stays.

## Actual native qualification

[CI50724899277](https://github.com/levibroeksma/dungeon-mastery/actions/runs/50724899277),
job156525387731/head9f8fe42fe2f0b6d5392a2a582872491a592b6c96, passed441
Python tests and fresh repository security review before this real operation.
The combined capture correction had actual failed-output Red→Green fixtures;
an independent final source reviewer found no additional material gap. Neither
review nor synthetic tests were reported as native qualification.

The actual probe ran2026-12-21T04:02:27.034407Z–04:02:32.637311Z. Fresh
source/finding, provided-tool and exact component gates passed before writing.
Metadata age was checked at04:02:28.606546Z and again before writing at
04:02:31.535434Z. All54 validated target libraries entered only the disposable
private sysroot; no installer overlay/script or provided sysroot was written.

The fixed invalid source failed with bounded decodable native output and
reason=exit. The actual pure core then compiled as an rlib and the fixed
health-export probe linked as a cdylib. The result had a valid version1 WASM
header and1614768bytes, SHA-256
`e3a5efba7d19063c9d2df5c5b076fc35d5712de5a9720a264165f521967b8d80`.
The core rlib SHA-256 was
`e7b4562eb96010e9c385d75aaea7a5fe99a7ead69f10db1f94828b66bba44250`.
Final tool/linker/core bindings matched, the provided WASM target stayed absent,
and the private directory was removed before a success report was returned.

The unchanged subsequent provided-target guard failed at04:02:32.7072618Z;
later steps were skipped. Identity50724899271 and IDregistry50724899362 passed.
**Whole CI remains red, PR83 draft, and all complete issue25 criteria open.**
This proves only the fixed first-party WASM compile/link operation, without
executing the WASM or proving SDK, bindings, HTTP or a local Worker runtime.
A later operation must repeat its entire applicable gate; this historical
report is no reusable installation or execution permit.
