# E01-M04-02 — Compare npm registry and locked edges

Partial #21 after human-merged #60. Base main. Follow the
[dependency policy](../supply-chain/dependency-policy.md).

## Contract

`inspect_npm_registry_graph(manifest_bytes, lock_bytes)` first checks the existing
exact-pin declared npm graph. Only then query canonical metadata. For each unique
package/version, one response supplies publication/identity, artifact declaration
and normal/dev/optional dependency pins. Compare those pins with every location's
outgoing locked edges. Return immutable graph and registry evidence bound to the
same input bytes, never an install permit. Injected lookups are controlled test
seams, not an external approval API or trusted persisted evidence.

| Criterion | Required result |
| --- | --- |
| REGEDGE-1 | Reject unsupported/malformed local graph before any lookup |
| REGEDGE-2 | One strict response per unique npm candidate supplies age, source/checksum and exact dependency pins; retain existing transport limits |
| REGEDGE-3 | Reject missing, extra or version-mismatched registry/locked edges at any location, including shared candidates with different local edges |
| REGEDGE-4 | Share the exact-pin/unsupported-semantics predicate with local graph checks; reject malformed/range/peer/override declarations |
| REGEDGE-5 | Preserve existing artifact/age-only API behavior and identity/endpoint/clock/source/hash comparisons; failures yield no partial result |

Missing dependency groups mean an empty group, per the supported metadata shape;
malformed groups reject. Compare the union of normal/dev/optional exact pins;
conflicting groups reject. This deliberately conservative subset compares all
three groups even where a real installer would omit published dev dependencies.
Such a package may reject; do not infer installation-mode or platform coverage.
The local root is bound to the supplied manifest, not looked up in the registry.

## Evidence and limits

Use hermetic public-API red/green tests for same-response extraction, valid graph,
omitted/extra/wrong-version edges, duplicate locations, failed registry declarations,
pre-I/O rejection and existing integrity/age failures. Run relevant/full tooling
checks and actual CI. Five files only: this spec, graph/registry/binding modules
and focused tests. No workflow/config/identity changes or new dependency.

This compares declarations from the existing trusted HTTPS metadata path. It does
not independently authenticate a publisher, verify artifact bytes, resolve ranges,
prove Cargo edges or complete npm target/feature/peer/install semantics. Registry
availability/size/socket-timeout limits remain. No live registry request, artifact
download/install/execution, resolver, cache, product, resource/deployment/cost,
migration, flag or global ID. #21 stays open; package changes remain blocked until
all required proofs and normal installation-path enforcement are accepted.
