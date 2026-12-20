# Fixed private Worker workspace metadata candidate

Status: internal #25 work in draft PR83; native workspace proof pending.
Base e27ba9b. This extends the existing metadata observer only. It activates no
repository application/root manifest and grants no installation/build approval.

The opt-in `--workspace`, `observe(..., workspace=True)` and
`parse_lock(..., workspace=True)` select one fixed private virtual workspace:
resolver2, members apps/api and crates/domain. Domain is the existing exact
edition2021 dungeon-mastery-domain0.0.0 manifest, without dependencies. The
edition2021 dungeon-mastery-api0.0.0 cdylib depends on that core by the fixed
../../crates/domain path and exact worker+worker-macros0.9.0; no extra features.
Only first-party metadata stubs and nonexecuted build markers are written.

The default single-crate profile remains unchanged. Unknown non-bool modes reject
before sockets/processes. Workspace locks require exactly two local records,
without source/checksum, API-to-domain plus the two pins, no domain edges and no
registry-to-local edge. Extra local packages, versions, root reversals, sources,
checksums and dependency changes reject. Existing structural reachability,
registry source/checksum and all-selected API/precise48h checks remain mandatory.

Reuse the existing fixed generate-lockfile process, provided tool hashes,
filtered synthetic qualification, metadata-only gateway, sanitized environment,
source/output/artifact/cache/marker/target checks, deadline and report caps.
Workspace progress/final reports identify their distinct metadata-only scope and
all three input manifest hashes. No active feature/cfg resolver or actual Worker
build is claimed. The root manifest hash is separately retained.

Verification: public parser/observer boundary tests first Red; reject local-core
provider edges, extra local/source/checksum records, reverse edges and changed
private inputs. Discovery never runs Cargo/provider reads. Only coordinator
source review and explicit CI can establish native workspace resolution; no
mocked positive run is native evidence. Full #25 remains incomplete.

## Python evidence before coordinator native invocation

The initial three public workspace cases were Red with18 subcase errors because
`workspace` was absent from the parser/observer signatures. The fixed opt-in
implementation then passed those cases alongside all13 existing graph cases.
Additional deliberately NEGATIVE mocked observer checks reject changed root,
core and API manifests, a package-local build marker and target output; the
otherwise structurally valid case rejects at the first worker API read. It
therefore proves local members are skipped without pretending a mocked native
success is actual Cargo evidence. Semantic manifest assertions bind exactly the
two members, resolver2, cdylib, core path and two pins; the core bytes also match
the existing real manifest in the repository.

The marker is apps/api/build.rs, where Cargo would recognize it, not an unused
build.rs beside a virtual root. The private core has no build script. Input file
inventory and unchanged byte checks cover both nested manifests and both source
stubs before progress/API records can be emitted. All three manifest hashes,
member paths and distinct metadata-only profile/scope are in workspace reports.
Default single-crate report shape is retained. Actual workspace observation,
SDK build, runtime and installation proof remain pending explicit CI.


## Actual native evidence

[Run50688441702](https://github.com/levibroeksma/dungeon-mastery/actions/runs/50688441702),
job156409846011/head eb0253f47397b27e2b00e581c4300f4510db9f23, passed411
Python boundaries, fresh repository security review, original qualification,
native core, original SDK observation and the new fixed workspace observation.
The final workspace report completed2026-12-20T22:28:07.947012Z with profile
`observed-worker-workspace-lock-and-metadata-not-install-approval`:83 lock nodes,
exactly two fixed local records and81 corroborated registry records,80 index
packages,81 metadata HTTP requests, zero artifacts and no build/source-cache/
target output. The three input manifest hashes are:

| Input | SHA-256 |
| --- | --- |
| Cargo.toml | f1e998d1522a97837f545cbf3161da1acd063b2cdbf615eb5d578bbf52d36c4e |
| apps/api/Cargo.toml | f674ac4a7d062eb43088ebfc2f71a1f032cace5c81f2049e65574890993f1605 |
| crates/domain/Cargo.toml | ed166c8f7366920550e1ba32af0ece99395e809571edbab0ef0a90949fb5c284 |

Workspace lock SHA-256:
`db5c538d6e51ba3b30e115d834ed1ce6e4809e3e76af22f9d729ab74c7ce8321`.
The selected81 package/version/checksum tuples exactly match the earlier fixed
SDK observation; that comparison does not refresh its separate advisory snapshot.
All selected precise API age/checksum/identity/declaration checks passed afresh.
Two known-young index hints were excluded: smallvec1.16.7 and newly published
tokio1.55.0 (index publication2026-12-20T19:49:08Z). Original index reads total
9533209 bytes; retained served metadata9526081 bytes. No missing/old hint could
substitute for a selected exact-version API age check.

The unchanged target guard then failed: WASM target directory unavailable;
no installation attempted. Later steps were skipped. Identity50688441690 and
IDregistry50688441657 passed, but the WHOLE CI/PR remains red and draft. These
private metadata inputs are not activated repository application manifests,
compiled Worker code, an independent feature/cfg evaluator or installation
permission. Actual build/runtime and the whole #25 criteria remain open.
