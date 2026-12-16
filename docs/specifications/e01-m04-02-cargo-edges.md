# E01-M04-02 — Declared Cargo lock edges

Partial #21, after accepted #46/#48/#49/#51/#53; base main after #56.
Follow the [dependency policy](../supply-chain/dependency-policy.md).

## Contract

Pure API `inspect_cargo_edges(manifest_bytes, lock_bytes)` reuses the supported
Cargo inventory parser and returns its exact input hashes with immutable nodes
and edges keyed by (name, exact version). No package manager, network, filesystem
or artifact operation. This is declared structure, never an installation permit.

| Criterion | Required result |
| --- | --- |
| EDGE-1 | One local root and canonical registry entries; each declared dependency reference resolves to exactly one present node; optional version disambiguates names |
| EDGE-2 | Root normal/build/dev declarations explicitly pin `=version`; each pin is a root edge and the exact declared root-edge set matches those pins |
| EDGE-3 | Reject missing/ambiguous references, duplicate edges, malformed lists, unreachable nodes and mismatched versions/root edges |
| EDGE-4 | Reject workspaces/aliases/non-registry sources via existing parser, and unsupported root feature/target/optional/custom dependency options; no silent range/feature resolution |
| EDGE-5 | Preserve exact-byte inventory binding and typed sanitized rejection; do not claim registry edge completeness or safe installation |

Supported reference forms are `name` and `name version`; qualified source forms
and all other reference syntax conservatively reject. Exact pins accept only one
leading `=` followed by the existing exact-version predicate, no range evaluator.
Root package identity is a node as well. All registry nodes must be reachable
from it; cycles among reachable declared nodes are not Cargo validity proof and
are not separately interpreted here. Unused lock entries conservatively reject.
Root feature/target sections and dependency-table options beyond `version` are
unsupported. Transitive edge ranges, feature/target selection and omitted edges
cannot be authenticated from a lockfile; registry/index edge metadata and safe
resolution remain required. npm graph checking is not added in this slice.

## Verification and limits

Red public API tests before implementation; positive normal/dev/build references,
version disambiguation, negative references/declarations/closure, malformed input
and immutable byte binding. Run the existing dependency/tooling suites and real CI.
Three child files only: this spec, module and tests; no workflow/config changes.
No dependencies installed, product code, resources, costs, deployment, migrations,
flags or global IDs. Keep #21 and all full-gate criteria open. Parsing is not
artifact-byte verification, vulnerability approval or frozen-lock install proof.
