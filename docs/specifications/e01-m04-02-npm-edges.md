# E01-M04-02 — Declared npm lock edges

Partial #21; base main after #58. Prerequisite policy, metadata, inventory and
Cargo declared-edge slices are human-merged. Follow the
[dependency policy](../supply-chain/dependency-policy.md). No install permission.

## Contract and acceptance

`inspect_npm_edges(manifest_bytes, lock_bytes)` uses the existing npm lock-v3
inventory parser. Return immutable location/name/version nodes, location-pair
edges, the local root and the inventory's exact input hashes. Read supplied bytes
only: no filesystem, network, package manager, candidate resolver or artifact I/O.

| Criterion | Required result |
| --- | --- |
| NPM-1 | Read normal/dev/optional root edges and normal/optional installed edges; selected pins must be exact; see [selection amendment](e01-m04-02-npm-selection.md) |
| NPM-2 | Inspect a dependency at the declaring package's nested node_modules first, then each package ancestor and root; the first present candidate must have the exact name/version |
| NPM-3 | Keep equal package/version entries at different locations distinct; support scoped names and terminate reachable cycles |
| NPM-4 | Reject missing targets, nearest-version mismatch, conflicting pins, malformed declarations and unreachable entries |
| NPM-5 | Reject peer, bundle, workspace and override declarations in this subset, including on manifest/lock root; reuse existing source/alias/integrity input checks |
| NPM-6 | Bind all structure to exact manifest/lock bytes and return typed sanitized failures; do not establish omitted registry edges or installation safety |

Nearest-location lookup checks an already declared exact lock graph. It does not
choose a version from a range or implement npm's complete runtime/resolver model.
Root identity requires an explicit exact name/version. All present entries must
be reachable; stale/unselected lock entries conservatively reject. Repeated equal
pins across dependency groups describe one edge; conflicting pins reject rather
than applying npm override precedence. Missing optional targets also reject.
Peer/bundled/platform/feature semantics, exports/self-reference behavior, registry
edge authenticity/completeness and range resolution are not proven. A cycle is
traversed, not approved as a valid install graph. Keep #21/full-gate criteria open.

## Verification and limits

Use synthetic byte fixtures and public-API red/green steps: exact root/transitive,
hoisted/nested/scoped references, conflicts, unsupported declarations, malformed
inputs, closure, cycles and hash binding. Existing read-only dependency CI discovers
the tests. Three-file scope: this spec, graph module and focused npm tests.
No packages installed/downloaded, product features, resources, deployment, costs,
migrations, flags or local IDs. Actual artifact verification, authoritative full
graph proof, frozen-lock reproduction and install-path enforcement remain missing.
