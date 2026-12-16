# E01-M04-02 — Compare Cargo registry and locked edges

Partial #21 after human-merged #61; base main. Follow the
[dependency policy](../supply-chain/dependency-policy.md). No install permission.

## Source contract and scope

crates.io returns version metadata and dependency rows at separate endpoints.
The [controller](https://github.com/rust-lang/crates.io/blob/d0895f4a85bac252c7f11f688c5a49798ce17772/src/controllers/version/dependencies.rs)
loads all dependencies belonging to the requested version, without pagination.
The [response type](https://github.com/rust-lang/crates.io/blob/d0895f4a85bac252c7f11f688c5a49798ce17772/crates/crates_io_api_types/src/lib.rs)
defines version_id as the parent version ID, crate_id as the target name, plus
req, kind, optional, default_features, features and target. It omits alias names.
A read-only live probe of serde 1.0.200 confirmed version ID 1131884 on both
responses; it also exposed ranges, optional and target declarations unsupported
by this subset. The probe did not approve that package or download artifacts.

`inspect_cargo_registry_graph(manifest, lock)` checks the local exact-pin graph
before I/O, then compares each locked candidate's outgoing canonical name/version
pairs with strict registry declarations. Reuse existing age, endpoint, source,
checksum and input-hash comparisons. Return immutable graph/registry evidence.

| Criterion | Required result |
| --- | --- |
| CARGO-REG-1 | Reject unsupported local structure before lookup |
| CARGO-REG-2 | Two bounded canonical GETs per unique candidate: version metadata then /dependencies; row version_id must match the positive integer version.id |
| CARGO-REG-3 | Accept only exact =version requirements, normal/build/dev kinds, nonoptional/default-enabled dependencies, empty explicit features and null target; version feature map must be empty |
| CARGO-REG-4 | Reject missing/extra/version-mismatched edges, malformed/unknown response fields, duplicate row IDs/declarations, endpoint/time mismatch and failed transport; no partial success |
| CARGO-REG-5 | Preserve existing npm/artifact/age-only behavior; share exact Cargo pin and edge-comparison predicates |

Union normal/build/dev exact pairs; repeated pairs across kinds collapse. Distinct
versions stay distinct. Duplicate same-kind/name/version rows reject. The local
root is bound to the manifest, not queried in the registry. Dependency retrieval
must be aware UTC and no earlier than version retrieval; this is not an atomic
server snapshot. Standard transport TLS, redirect, byte and socket limits apply.
Unsupported features/targets/optionality/ranges conservatively block; alias,
resolver, installation-mode and target completeness are not proven by this API.
Injected lookup records are controlled tests, not externally trusted approvals.

## Verification and limits

Use synthetic two-response fixtures and public-API red/green tests for ID/time/
endpoint binding, unsupported/malformed data, duplicates, versions, graph mismatch
and pre-I/O rejection. Run relevant/full tooling tests, bootstrap, source/link/
scope checks, identifier validation and actual CI. Five files: spec, graph,
registry/binding modules and focused tests. No canonical policy/config changes.
No package install, artifact download/execution, resolver, cache, product,
resource/deployment/cost, migration, flag or local ID. Cargo aliases/features,
artifact bytes, complete graph proof, frozen-lock reproduction and installation
path enforcement remain missing. #21 stays open and package changes blocked.
