# Selected standard-library finding classifications

Task #25 / draft #83. Manual classification of six historical findings for the
official stable rust-std1.100.1 wasm32-unknown-unknown component, conditional on
every literal release/manifest/archive/commit/inventory binding in the
[component review](rust-std-component-review.md). A supplied version string
alone cannot consume these conclusions. No executable admission predicate,
security exception, installation permit or compiler/Cargo attestation is added.

## Review specification

Retain each finding's own namespace, explicit affected condition, fixed release
and residual platform/channel caveats. Correlate promised fixes with actual
release posts. Assertions: exactly six unique findings, immutable source blobs,
and counterexamples preserving affected versions, residual targets and nightly
limitations. The counterexamples are manual review assertions, not claimed
automated test results. Commands quoted in source documents are never executed.

## Applied classifications

| Finding | Explicit source condition | Fixed component assessment |
| --- | --- | --- |
| CVE-2018-1000657 | Historical RustSec std record: VecDeque::reserve affected >=1.3.0,<1.22.0; patched >=1.22.0; unaffected <1.3.0. | Official stable1.100.1 is in this finding's patched range. No range is inferred for another finding. |
| CVE-2018-1000810 | str::repeat fix announced for1.29.1; actual1.29.1 release confirms overflow behavior correction. The pinned cargo-audit article supplies the ID association absent from the original pending-CVE advisory. | The selected official stable release postdates this explicit fix. This classifies the historical issue, not all memory-safety defects. |
| CVE-2019-12083 | Error::type_id stable1.34.0/1.34.1 affected; actual1.34.2 release destabilizes it. The advisory explicitly retains a nightly caveat. | The selected official stable component is outside those affected stable releases. No reuse for nightly or changed unstable/bootstrap configuration. |
| CVE-2022-21658 | remove_dir_all affected1.0.0–1.58.0; actual1.58.1 release confirms mitigation, with advisory exceptions macOS<10.10 and REDOX. | The selected release postdates1.58.1; wasm32-unknown-unknown is neither residual target. Its filesystem limitations are context, not a general unreachability waiver. |
| CVE-2024-24576 | Windows batch invocation condition, initial fix1.77.2. The later43402 disclosure identifies an incomplete fix for trailing whitespace/periods. | The selected target is not Windows. Never use1.77.2 alone to clear both Windows findings. |
| CVE-2024-43402 | Windows trailing-whitespace/period batch condition before1.81.0; actual1.81.0 release confirms its fix. | The selected target is not Windows and the official stable release postdates the explicit1.81.0 fix. Host tools remain separate. |

These finding-specific historical classifications are conditional on the fixed
official component identity. No unresolved finding is waived; no absence of
unknown defects or subsequent reintroductions is promised. The other candidates
in the [137-path ledger](rust-toolchain-candidate-manifest.md), compiler issue
histories, tool/embedded-library provenance and source-rendering obligations
remain separate. Overall toolchain review is incomplete.

## Counterexamples requiring rejection or further review

| Changed input | Required outcome |
| --- | --- |
| std1.20.0 using VecDeque::reserve | Explicit affected range; block. |
| std1.29.0 using str::repeat | Recorded fix has not been reached; block. |
| stable std1.34.1 implementing Error::type_id | Explicitly affected stable release; block. |
| nightly labeled1.100.1 or unstable/bootstrap configuration | Outside selected channel/profile; no reuse. |
| std1.58.0 on a filesystem target | Explicitly affected independently of age; block. |
| std1.58.1 on REDOX or macOS10.9 | Residual mitigation exception; no clearance. |
| std1.77.2 on Windows with the43402 batch-path condition | Initial fix insufficient; block later finding. |
| Cargo1.100.1, arbitrary std bytes or another target | No tool/byte/target authorization from this review. |

## Verified immutable evidence

Fresh documentation reads matched these blobs. Blog paths below are under
[content at2481c3f4704acf1c747d38188013113312cea3a8](https://github.com/rust-lang/blog.rust-lang.org/tree/2481c3f4704acf1c747d38188013113312cea3a8/content).
An announcement promising a future fix is distinguished from its release post.

| Path | Git blob SHA |
| --- | --- |
| Security-advisory-for-std.md | 993a8f4c1105711c993b983e4ef508440b5a56ac |
| Rust-1.29.1.md | 332d67ff4fe3c3afc207d2ab56c2a6fc7112d2e3 |
| Security-advisory.md | c30e2e3d535b1ba74297b8d2b2e3e9c836bb120b |
| Rust-1.34.2.md | 407af46b57f724d57cb430137d693be4c9f43ec5 |
| cve-2022-21658.md | d7bdc9256741ca8bc2b33ef8531dad041eae63f1 |
| Rust-1.58.1.md | f598132f8830e7e9acf0402520e31282ffb9c42e |
| cve-2024-24576.md | a41bf7e130b6256225aabea8a620b0e3e0fc92ce |
| cve-2024-43402.md | 7c65c3a7911f0ad49c61aff09835aca89a5466d2 |
| Rust-1.81.0.md | 904f24d8b478c43a5565e7f543dea87e42167ea8 |

The VecDeque source is [RustSec's historical std record](https://github.com/RustSec/advisory-db/blob/c5d0516f42507460e57f18636b3dccc07e4344cb/rust/std/CVE-2018-1000657.md),
blob87c118e5fa34e3619983f20cd95ec4d856782ff3. The repeat ID association is in
inside-rust/Keeping-secure-with-cargo-audit-0.9/index.md at the blog pin,
blob19abce3b6a5088526c1ec63fa5195df585420ad9. Neither source turns a component
review into general RustSec coverage for current rustup-delivered tools.
