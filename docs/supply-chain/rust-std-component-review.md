# Rust WASM standard-library component: read-only review

Task #25, ongoing draft #83. This is a bounded source/age/bytes/inventory result,
not installation approval, advisory clearance, compiler qualification or a
successful Worker build. Existing npm/Cargo gates and the Worker-target blocker
remain unchanged. No sysroot was modified and no installer or payload ran.

## Fixed candidate and sources

- Component: Rust `rust-std 1.100.1`, target `wasm32-unknown-unknown`.
- Compiler string in the official manifest:
  `1.100.1 (20ddd0171 2026-11-25)`, matching the earlier provided native CI compiler.
- Canonical release:
  `https://api.github.com/repos/rust-lang/rust/releases/tags/1.100.1`,
  release ID `460993504`, published `2026-11-27T19:31:41Z`.
- Version manifest:
  `https://static.rust-lang.org/dist/channel-rust-1.100.1.toml`.
  Literal SHA-256:
  `5b7037aed7436905b9c8ebc5af92554df9e045408a294a8f08f216ff7687d273`.
- Fixed gzip artifact:
  `https://static.rust-lang.org/dist/2026-11-27/rust-std-1.100.1-wasm32-unknown-unknown.tar.gz`.
  Literal SHA-256:
  `d32ec64a90451a011a30f179c44b50e3e32b5e250ae847b1f84b4c6a5d3cd759`.

The GitHub publication instant is checked with the existing UTC age predicate,
not inferred from the compiler build date or date-only manifest. Fresh metadata
must match every literal before acquiring archive bytes. Gzip bytes must match
the literal before decompression. Saved results cannot authorize later use.

## Actual result

After 373 local boundary tests passed and a fresh repository review returned no
findings, `python3 tooling/rust_component.py` completed at
`2026-12-20T04:21:37.073124Z`. It validated age greater than 48 hours and produced
54 library-file hashes from 104,294,400 decompressed tar bytes. The inventory
matched the single component and every `file:` entry in its installer manifest.
Links, sparse files, traversal, duplicate names, undeclared files, unsupported
selected paths and malformed/oversized compressed content are rejected.

The inert overlays were COPYRIGHT, LICENSE-APACHE, LICENSE-MIT, README.md,
builder-config, components, git-commit-hash, git-commit-info, install.sh,
rust-installer-version, the component's manifest.in and version. They were read
and hashed in memory; no filesystem extraction or script execution occurred.
An earlier read of the separately pinned xz variant matched its hash but failed
the 128 MiB decoder-memory cap. The profile changed to the independently pinned
published gzip variant; the xz cap was not increased.

Independent source reviewers examined the pinned Rust packaging and the fixed
gzip reader. They found no blocker for read-only acquisition/inventory; they did
not run the reported tests or acquire artifacts. Rust installer source at commit
`20ddd01716a87c0fcf06ae4752d85a4abc15bcdf` copies a target library stamp into one
component with no installer dependency resolver. Compiler/linker/runtime remain
external prerequisites; this is not a selected crates.io SDK graph.

The archive version, full git commit and commit-info fields were subsequently
read and matched the exact compiler/release. The reader now requires all three
explicit bindings; changed-field fixtures failed before the check and pass now.
This correlates content, not the identity of an installed executable.

## Open boundaries

This component reader remains read-only. The separate
[fixed private first-party WASM profile](../specifications/private-rust-wasm-probe.md#actual-native-qualification)
now has actual gated materialization, negative compile and positive compile/link
evidence for its exact provided tools, source/component bytes and disposable
destination. This closes that operation only; later builds must repeat every
applicable gate. Do not query an invented `rust-std` crate name and interpret an
empty result as toolchain security clearance.
SDK Cargo features/transitives, macros/build code, bindgen, Wrangler/workerd and
actual local Worker behavior still require their complete proof. This review
introduces no installer, download fallback, gate waiver or saved approval flag.


## Selected known-finding classifications

The [six-finding review](rust-std-known-findings.md) applies the recorded stable
release and target conditions to this fixed component, with explicit affected
version, nightly, residual platform and incomplete Windows-fix counterexamples.
Its primary disclosures are correlated with actual release posts. It does not
clear arbitrary provided tools, complete the other candidate dispositions or
change this reader's no-extraction/no-installation boundary.
