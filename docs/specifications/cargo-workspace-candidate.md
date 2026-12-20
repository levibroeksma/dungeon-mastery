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
