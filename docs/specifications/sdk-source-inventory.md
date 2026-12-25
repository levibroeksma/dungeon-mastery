# Fixed Worker SDK source inventory

Status: implementation under review for #25 / PR #83. This is a bounded
read-only step toward [Worker proof](worker-proof.md), governed by the existing
[dependency policy](../supply-chain/dependency-policy.md) and
[security review](../supply-chain/security-review.md). It grants no installation,
source-role acceptance, build, runtime or deployment permission.

## Contract and prerequisites

`observe_sources(cargo, rustc)` and the CLI accept only the two physical tool paths.
No caller clock, candidate, saved report, URL, output root, cache, keep or skip
option exists. The first external stage is a fresh
`cargo_candidate_graph.observe(..., workspace=True)` using the existing provided
tool qualification and complete canonical index/API correlation. Its progress
output is suppressed: failure at any later stage withholds the complete report.

The fixed private API/core workspace must retain exactly two local packages and
81 registry records. Its virtual manifest SHA-256 is
`f1e998d1522a97837f545cbf3161da1acd063b2cdbf615eb5d578bbf52d36c4e` and lock SHA-256 is
`db5c538d6e51ba3b30e115d834ed1ce6e4809e3e76af22f9d729ab74c7ce8321`.
Parse the returned actual lock bytes with the existing workspace lock parser;
require exact graph equality, fixed manifests, tools, scope, qualification and
one checksum-bound index/API candidate for every selected registry tuple. All
observations must be from the current invocation, with real UTC age at least
48 elapsed hours and nondecreasing clocks. Missing/unknown/young/yanked/source
or declaration evidence fails the whole phase.

Next call the existing `fetch_advisories('cargo', package, version)` for all 81
tuples. Require their exact bindings, three canonical query endpoints, invocation
timestamps and zero active findings. Any unavailable result or unresolved finding,
including the last package, blocks before the first artifact request. No exception
or prior report can replace that gate. Recheck tool/core/input bindings before
and after external phases, before the first artifact and before returning.

## Source boundary

Only after that complete gate, read each literal canonical HTTPS endpoint
`https://static.crates.io/crates/NAME/NAME-VERSION.crate` once. Requests carry no
supplied authentication, request identity encoding, preserve system TLS/proxies
and reject redirects, Link, duplicate structural headers, encoded transfer bodies,
unexpected endpoint/status, malformed lengths and oversized responses. Compare
the selected fresh checksum before calling the existing bounded in-memory
`dependency_install._unpack`; never extract to disk or run package code.

Reject unsafe paths, links, special files, duplicate members, configuration
overrides and archive limits before cataloguing any source. Require the normalized
`Cargo.toml` exact package/version. Inventory `Cargo.toml.orig` and
`.cargo_vcs_info.json`, if present, as hashed data. Catalogue dependency/target and
feature declaration hashes/counts, explicit or implicit build scripts, procedural
macro declarations, explicit/implicit binaries and named code-generation-related
files. Both Cargo spellings `proc-macro` and legacy `proc_macro` require boolean
values; simultaneous spellings reject as ambiguous. These are structural declarations and filename hints, never a semantic
range/feature/cfg/reachability/role or source security review. Complete per-file
path, byte count and SHA-256 plus a deterministic aggregate bind every file,
including unrecognized source roles. No raw source, command values, tokens,
provider errors or response headers escape into reports.

Limits: 16 MiB compressed per archive, 128 MiB compressed total, existing 64 MiB
expanded tar stream and 5,000 members per archive, 512 MiB expanded regular-file
bytes total, 20,000 files total and an 8 MiB complete report. Socket timeout is
15 seconds. A 600-second monotonic budget is checked between stages and package
operations, including immediately before the first artifact. These are bounded
in-process checks, not a hard sandbox, asynchronous interrupt, atomic snapshot or
kernel memory/time quota. End checks revalidate actual UTC, age and unchanged
tool/core/manifest-lock bindings; failure returns no partial success report.

## Acceptance and evidence

| Condition | Required observable outcome |
| --- | --- |
| Wrong fixed profile/hash/graph/candidate/declaration/age or unavailable metadata | Block before artifact acquisition |
| Missing/mismatched/advisory finding, including tuple 81 | Block every artifact request |
| Redirect/duplicate/Link/encoding/length/status or transport error | Fixed bounded failure, no provider details |
| Checksum mismatch | Archive parser is never called |
| Malicious/unsupported archive or package identity mismatch | No catalogue returned, extraction or execution |
| Valid synthetic archive data | Complete deterministic hashes and structural capability catalogue |
| Binding drift, exceeded limit/deadline or final clock/age failure | Withhold the entire report |

Use synthetic dependency-free unit fixtures only. Orchestration fixtures always
end in rejection; they do not manufacture positive native-tool qualification.
Positive catalogue/transport fixtures are data only. Focused and full regression
results and independent coordinator review accompany the final frozen files.
No live artifact acquisition, SDK source review or native SDK build is performed
by this implementation slice. Future source-role review and an SDK build must
freshly repeat their complete applicable gates.

## Coordinator review and current execution limit

The preserved implementation was recovered from its isolated worktree and
reviewed independently. A real synthetic regression exposed the legacy
`proc_macro = true` false negative; after the strict alias fix, all 26 focused
tests and 467 tooling tests passed (1.794s and 29.988s). These are dependency-free
synthetic checks, not positive native SDK qualification or source acquisition.

The literal lock above remains deliberately unchanged. Actual CI50770646820 on
2026-12-21 observed a different workspace lock
`014f4f55c188f00baa04eb7ee0ac4f20d73c4d22ede46934b4e614c6fcd1fbde`
after a formerly young version aged into eligibility. This operation must reject
such drift before every archive request. Review the complete actual graph/lock
diff and deliberately select a new fixed candidate before enabling this command
in CI; do not copy a newly returned digest into an admission predicate at runtime.
No SDK archives have been acquired with this implementation. The command is not
wired into the workflow while that candidate review and the repository security
gate remain incomplete.
