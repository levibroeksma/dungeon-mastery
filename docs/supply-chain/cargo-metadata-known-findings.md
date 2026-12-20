# Cargo findings in the fixed metadata-only role

Task #25 / draft #83. Source-bound manual role assessment, not a general Cargo
clearance, security exception or installation/build permission. Version strings
and embedded-library self-reports do not attest arbitrary provided binaries.
The actual metadata profiles require their existing exact tool hashes first.

## Specification and selected role

Evaluate each finding against the actual fixed operation and preserve the
condition that makes it relevant. Do not transplant Rust distribution versions
into Cargo or embedded-library version namespaces. Counterexamples must reject
role reuse rather than inheriting a blanket patched-release assertion.

The existing qualified generate-lockfile profiles use fresh private HOME and
CARGO_HOME, fixed first-party manifests, a loopback sparse replacement and
rejecting artifact sink. Canonical index/API HTTPS reads occur in Python,
separately from Cargo. All index source declarations are checked before serving
rows to Cargo; alternate/git/path/artifact dependencies are unsupported except
the one fixed first-party API-to-core path in the private workspace. The actual
runs report zero artifact requests, no source/extraction cache or build output.
Native environments omit project/GitHub/registry credentials and inherited
wrappers/configuration. This is a trusted-provided-tool profile, not an OS
network/process sandbox or protection against a malicious host/toolchain.

## Finding-specific conditions

| Findings | Pinned disclosure / release observation | Current metadata-role assessment |
| --- | --- | --- |
| CVE-2019-16760 | Cargo<=0.26.0 ignores package renaming; Rust distributions through1.25 affected,1.26 onward not affected. | The fixed provided Cargo1.100.1 is outside that explicit historical Cargo range; index/API alias correlation is still independently required. No old-tool reuse. |
| CVE-2020-1967 | Rust1.43.1 updates Cargo's OpenSSL to1.1.1g. This is an embedded-library observation, not a universal Cargo-version predicate. | Cargo receives loopback HTTP metadata, not remote TLS inputs, in this role. Python HTTPS has separate environment/library trust; no OpenSSL linkage clearance is inferred. |
| CVE-2022-36113; CVE-2022-36114 | Malformed alternate-registry archive extraction; Rust1.64 fix announcement, crates.io server protections stated. | Cargo receives no package archives and performs no extraction. Registry/operator protections are not used as a substitute for the no-artifact invariant. |
| CVE-2022-46176 | Cargo SSH host-key verification before Rust1.66.1; Git HTTPS-to-SSH rewrites can matter. | Fixed source is loopback sparse HTTP, with no git/SSH dependency or index operation. Another source/configuration invalidates this role assessment. |
| CVE-2023-38497 | UNIX extraction/cache permissions before Rust1.71.1; release mitigation also addresses previously extracted caches. | No extraction and no reused source cache in these private runs. This does not clear shared existing caches or their permissions. |
| CVE-2026-33055; CVE-2026-33056 | Rust1.94.1 release confirms Cargo tar fixes; disclosure distinguishes alternate-registry exposure and crates.io protections. | Archive acquisition/extraction is absent, independently of any registry protection claim. A future extraction mode needs its own review. |
| CVE-2026-5222 | Sparse third-party registry URL normalization can disclose credentials; Rust1.96 changes normalization. | No registry token enters Cargo; only the fixed loopback source is configured. Credentialed/multi-registry modes are outside scope regardless of self-reported version. |
| CVE-2026-5223 | Cross-crate symlink extraction/cache issue; announced fix Rust1.96.0. | No tarballs, symlinks from packages or extracted source cache enter Cargo. This does not authorize acquisition or unpacking. |
| CVE-2025-15661; CVE-2026-55199; CVE-2026-55200 | Rust1.96.1 release explicitly fixes three CVEs in libssh2 compiled into Cargo. | No SSH inputs/protocol in this fixed metadata role. Self-reported libgit2/libcurl/SSL versions cannot stand in for exact libssh2 provenance or approve another role. |

These thirteen historical IDs are assessed only for the stated operation and
bindings. Known fixed distribution releases are retained as evidence, not used
to invent embedded-library versions. The planned verbose metadata observation
is information for later review, never an admission predicate. Its own actual
behavior must be observed separately before being claimed. The other tool,
compiler, standard-library, source-rendering and SDK findings retain their own
namespaces and actual execution conditions.

## Concrete rejection assertions

A changed tool hash, unknown source schema, git/SSH source, third-party registry,
artifact request or reused source cache cannot consume this assessment. Passing
credentials or inherited Git/Cargo configuration into a new operation also
invalidates it. A future offline build, install, extraction, wrapper/tool download
or macro/build-script execution needs its own full source/age/bytes/role gate;
none is approved here. A clean snapshot is not freshness or unknown-flaw proof.

Existing negative boundary tests exercise foreign/unknown sources, forbidden
HTTP/artifact requests, changed tools/inputs and unexpected archive/cache/build
outputs. This manual table does not claim a new automated finding evaluator or
native negative security experiment. No quoted upstream command is executed.

## Immutable source evidence

All following documentation was freshly reread through the correct connected
account at blog commit2481c3f4704acf1c747d38188013113312cea3a8. Paths are under
[content at that revision](https://github.com/rust-lang/blog.rust-lang.org/tree/2481c3f4704acf1c747d38188013113312cea3a8/content).

| Path | Git blob SHA |
| --- | --- |
| Security-advisory-for-cargo.md | 782dc7099ccdd2b1def614912de74e3a0ded6918 |
| Rust.1.43.1.md | d7fb6326e67d3f7ffca73b1c8a294ca668e85521 |
| cargo-cves.md | 72a4d4f30ea2aed5977dadf691e34e2f9440649c |
| cve-2022-46176.md | deb5d17d697705b6f3890bc29aa5732dbd5a81ab |
| cve-2023-38497.md | f749e21d87b3aa9c6c293d43b4420ef1c6a982d3 |
| 1.94.1-release.md | 212a376d16438a36883c1575d45c1a48ba9283bc |
| cve-2026-33056.md | 8fdd087e46265483171b63704a1606dc177ff247 |
| cve-2026-5222.md | 17c81c51985a8ed65d62c94715da583cf2a40dcf |
| cve-2026-5223.md | c15261aeab00993f5e265ec92bab38574d24d5ab |
| Rust-1.96.1.md | 93e524bb42a285bdc0e435f106b87125dbd47189 |

See the [source ledger](rust-toolchain-candidate-manifest.md) and
[scope review](rust-toolchain-advisory-scope.md) for remaining coverage limits.
