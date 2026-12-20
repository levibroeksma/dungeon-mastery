# Rust toolchain advisory scope for the Worker proof

Task #25, draft #83. This is a source-bounded review packet, not advisory
clearance, an installation permit or proof that a compiler is a sandbox.
The [dependency policy](dependency-policy.md) and
[component boundary](rust-std-component-review.md) remain authoritative.

## Sources and actual freshness observation

Using the verified `levibroeksma` connection, fresh canonical GitHub reads at
**2026-12-20T11:22:37Z** observed:

| Source | Observed immutable revision/result |
| --- | --- |
| [Official blog main][blog-main] | `2481c3f4704acf1c747d38188013113312cea3a8` |
| Blog `content` tree at that revision | `e4f472bdf8bdc5c038ed53dc94f654b3a81d445e` |
| [Official website main][website-main] | `4625b4c7d072e3a00b28c74370f3b1022565ca00` |
| [RustSec main][rustsec-main] | `c5d0516f42507460e57f18636b3dccc07e4344cb` |
| [Rust latest release metadata][latest] | `1.100.1`, non-draft/non-prerelease, published `2026-11-27T19:31:41Z` |

These match the earlier candidate research. The actual blog repository is
**`rust-lang/blog.rust-lang.org`**; `rust-lang/blog` returns 404 and is not a
usable source identity. A fresh recursive listing at the pinned blog revision
reports `truncated=false`, 1540 entries and 788 Markdown files below `content`.
This review confirms that inventory and rereads selected primary sources; it
does not repeat or independently attest the earlier reading of all 788 files.

The pinned [official security policy][policy] says disclosure announcements are
copied to both the security mailing list and the Rust blog; mailing-list copies
are signed. It also says Rust tools assume fully trusted, reviewed source and
dependencies, and compiler/language soundness bugs are assessed case by case.
The policy supports selecting the blog as an official disclosure source; it
does not make a keyword scan a complete security analysis. This review did not
verify mailing-list signatures or independently enumerate its archives.
The policy provides security updates only for the most recent stable and latest
beta/nightly releases. The observed latest stable is currently the fixed1.100.1
candidate. A later latest-release change invalidates that current-support
observation; it is neither permission to float versions nor proof of a new CVE.

[RustSec's contribution policy][rustsec-policy] explicitly excludes rustc and
other rustup-delivered components from current crate-advisory scope. Historical
`rust/std` records are useful individual evidence, not complete current coverage.
An empty `rust-std` crate lookup cannot clear a distribution component.

## Separate the artifact and execution roles

| Exact role | Relevant evidence and boundary |
| --- | --- |
| Official `rust-std 1.100.1`, `wasm32-unknown-unknown` | Fixed release, manifest, archive hash, full Rust commit and complete selected-file inventory already have read-only evidence. This target component is not Cargo, rustup, rustdoc or an SDK dependency graph. |
| Provided Linux Cargo/rustc 1.100.1 and native-profile tools | Current CI reports physical executable hashes and versions, including rustdoc used by doctests. Version strings and successful native tests alone do not attest the complete compiler, linker, dynamic libraries or embedded Cargo libraries. The existing narrow provided-tool profiles are not general package-build approval. |
| Third-party SDK/build/macro/bindgen/runtime code | Requires its own exact graph, sources, age, bytes, execution roles and applicable findings. Neither the target archive nor Cargo's synthetic metadata qualification approves it. |
| rustup, Miri, mdBook and unrelated executables | Not selected by these profiles. Installing or invoking one later changes the scope and needs its own gate; a Rust version is not its version namespace. |

Pinned [target documentation][target] says `std::fs` always returns errors on
this target, thread spawning panics, and its default panic strategy is abort.
It also identifies LLD/`wasm-ld` as a linking requirement and `dlmalloc` as the
default allocator. These are concrete runtime/build constraints, not evidence
that every `std` API or unexamined dependency is safe. Do not introduce a nightly,
unwind, alternate target or extra tool as an implicit repair.

## Known candidate findings and scope observations

The prior finite research inventory contains 26 distinct CVE IDs. The following
groups preserve its namespace distinctions; they are not an automatic allowlist.
Selected primary articles, target documentation, policy and the historical
VecDeque record were reread for this packet. All blog paths below use [the pinned
revision][blog-pin]; article identity and exact details must be retained by a
future executable finding evaluator rather than inferred from these summaries.

| Findings | Explicit source observation | Scope consequence |
| --- | --- | --- |
| CVE-2018-1000657 | Historical RustSec `rust/std/CVE-2018-1000657.md`, blob `87c118e5fa34e3619983f20cd95ec4d856782ff3`: VecDeque reserve affected `>=1.3.0,<1.22.0`, patched `>=1.22.0`, unaffected `<1.3.0`. | A real known-affected version is available for a negative fixture. Do not apply this range to every std finding. |
| CVE-2018-1000810; CVE-2019-12083 | `Security-advisory-for-std.md`: repeat fix in 1.29.1. `Security-advisory.md`: stable Error::type_id introduced in 1.34.0, affected 1.34.0/1.34.1, destabilized in 1.34.2; nightly caveat remains in that article. | Official stable-release provenance and selected channel matter; a blanket rule for arbitrary nightlies is unsupported. |
| CVE-2022-21658 | `cve-2022-21658.md`: Rust 1.0.0–1.58.0 affected; 1.58.1 mitigations; macOS before 10.10 and REDOX remain exceptions. | The selected target has no filesystem implementation; those residual targets are not selected. A general predicate must retain target exceptions and reject known-affected 1.58.0. |
| CVE-2024-24576; CVE-2024-43402 | Windows batch invocation fixes in 1.77.2 and 1.81.0; the latter article explicitly describes the incomplete earlier fix. | Windows is neither the current Linux host nor selected WASM target. Never treat the first fix as sufficient for all Windows versions/conditions. |
| CVE-2019-16760; CVE-2020-1967 | Cargo dependency-renaming and embedded OpenSSL findings; release observations identify Rust 1.26 and 1.43.1 respectively. | Cargo/Rust release versions and embedded-library versions are separate namespaces. Target std inventory cannot clear a provided Cargo binary. |
| CVE-2022-36113; CVE-2022-36114; CVE-2026-33055; CVE-2026-33056 | Cargo extraction findings; `cargo-cves.md` identifies Rust 1.64 fixes, and `cve-2026-33056.md` identifies Rust 1.94.1. Articles describe crates.io server protections and alternate-registry exposure. | The synthetic proxy serves no artifacts or extraction inputs, but does not qualify real downloads/extraction. An alternate source needs explicit coverage. |
| CVE-2022-46176; CVE-2023-38497; CVE-2026-5222; CVE-2026-5223 | Cargo SSH host-key, UNIX cache permissions, alternate-registry credential/URL and cross-crate cache findings; prior source inventory records Rust release fixes 1.66.1, 1.71.1, 1.96.0 and 1.96.0. | Preserve host, protocol, credential, source and existing-cache conditions; never extrapolate an empty temporary cache into general Cargo clearance. |
| CVE-2025-15661; CVE-2026-55199; CVE-2026-55200 | `Rust-1.96.1.md` explicitly says three libssh2 CVEs are fixed by updating the library compiled into Cargo. | This article identifies a fixed Rust distribution release, not the exact embedded-library build of an arbitrary provided executable. |
| CVE-2018-1000622; CVE-2020-26297; CVE-2021-3013; CVE-2022-24713; CVE-2026-111943 | Respectively rustdoc, mdBook, a ripgrep example, third-party regex and rustup certificate-dependency scopes. `Rustup-1.29.2.md` names rustls-webpki/webpki-root-certs and the rustup fix. | Do not assign these tool/crate version ranges to rust-std. The existing native doctest profile already invokes rustdoc without plugin flags; the rustdoc advisory requires actively using its obsolete plugin feature and identifies a 1.27.1 fix. Other tools and later SDK crates still need their own actual coverage. |
| CVE-2021-42574; CVE-2021-42694 | Source-rendering/identifier concerns; prior inventory distinguishes 1.56.1 bidi lints from 1.53.0 identifier mitigations. | Review source and actual lint/flag/channel settings; do not relabel both as one compiler vulnerability with one invented fixed version. |

The pinned non-CVE [Miri cache warning][miri] is also relevant engineering
guidance: jobs that write public caches should not receive secrets; Cargo/Rust
does not guarantee secret environment variables stay out of outputs. Current
private-copy profiles use clean environments and disposable output, but this is
not an assurance about arbitrary future build scripts. The other source warnings
about malicious crate names/versions and registry account/phishing incidents
belong in the later exact SDK/package review, not a std version predicate.

## Smallest defensible next boundary

Before writing an executable approval predicate, record each selected role,
trusted source, exact bytes, channel/target, explicit known-finding conditions
and unresolved items. The finite review has no finding-disposition code or
installation path. It does not establish that all 137 earlier lexical candidates,
non-Markdown sources, mailing-list-only history or compiler soundness changes
have been semantically classified.

A source-freshness check can conservatively compare the freshly resolved
official blog `content` tree and policy source against reviewed literals. A
changed, missing, malformed or incomplete source blocks reuse pending review.
An unchanged tree proves only no change in that selected source since review;
it cannot complete an incomplete review or attest absence of unknown flaws.

Meaningful negative assertions for a later evaluator include affected 1.58.0,
the residual target exceptions, the incomplete Windows fix, mismatched tool
namespaces, changed source content and missing coverage. A known-affected input
must block independently of age/hash. Do not add a broad exception, cached
approval bit, automatic renewal or install-first experiment.

This note changes no gate or command. Compiler/target qualification, private
materialization/execution, all SDK tool/package roles and actual Worker runtime
remain open. No additional owner decision or access is requested by this review.

[blog-main]: https://api.github.com/repos/rust-lang/blog.rust-lang.org/commits/main
[website-main]: https://api.github.com/repos/rust-lang/www.rust-lang.org/commits/main
[rustsec-main]: https://api.github.com/repos/RustSec/advisory-db/commits/main
[latest]: https://api.github.com/repos/rust-lang/rust/releases/latest
[blog-pin]: https://github.com/rust-lang/blog.rust-lang.org/tree/2481c3f4704acf1c747d38188013113312cea3a8/content
[policy]: https://github.com/rust-lang/www.rust-lang.org/blob/4625b4c7d072e3a00b28c74370f3b1022565ca00/locales/en-US/security.ftl
[rustsec-policy]: https://github.com/RustSec/advisory-db/blob/c5d0516f42507460e57f18636b3dccc07e4344cb/CONTRIBUTING.md
[target]: https://github.com/rust-lang/rust/blob/20ddd01716a87c0fcf06ae4752d85a4abc15bcdf/src/doc/rustc/src/platform-support/wasm32-unknown-unknown.md
[miri]: https://github.com/rust-lang/blog.rust-lang.org/blob/2481c3f4704acf1c747d38188013113312cea3a8/content/github-actions-leaking-secrets-when-miri-output-is-cached.md

## Persisted lexical source inventory

The [complete candidate manifest](rust-toolchain-candidate-manifest.md) now
retains all137 pinned candidate paths/blob IDs/reasons and the previously missing
31-file non-CVE soundness subset. Its fresh enumeration verified788/788 Markdown
files from the same source pin at2026-12-20T21:20:06Z, reproducing32 CVE pages and
26 case-normalized IDs. This repairs source-inventory reproducibility. It does
not complete the semantic/version/role disposition of those candidates, prove
all linked issue histories or turn an unchanged-tree check into clearance.


## Cargo metadata role assessment

The [thirteen-ID Cargo assessment](cargo-metadata-known-findings.md) binds its
conditions to the existing fixed metadata-only operation, including no remote
Cargo TLS/SSH inputs, credentials, archives or reused extraction cache. It keeps
embedded-library provenance separate from distribution version announcements.
It grants no installation/build permission or reuse for a changed source/role.
