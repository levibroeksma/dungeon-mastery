# E01-M04-02 — Locked candidate inventory and input binding

Status: partial dependent draft; #21 remains open. Parent #49 at b41a5b3f,
branch test/e01-m04-02-registry-metadata; intended root main via #48/#46.
The owner permits dependent drafts before parent merge; no child readiness yet.
Follow the [dependency policy](../supply-chain/dependency-policy.md).

## Scope and acceptance

Parse supplied manifest/lockfile bytes without executing a package manager,
resolving versions, writing files or accessing the network. Return immutable
inventory records and SHA-256 bindings of the exact inputs, not an install permit.

| ID | Condition | Required result |
| --- | --- | --- |
| LOCK-1 | npm lock v3 | Read every registry package entry, including nested/scoped and dev/optional entries; root declarations match the supplied manifest |
| LOCK-2 | Cargo lock v3/v4 | Read all registry packages, allowing only the matching local root package; preserve exact versions, source and declared checksum |
| LOCK-3 | Unsupported or malformed input | Reject unknown formats, duplicate keys/records, mutable/alternate sources, workspace/link/path imports, malformed integrity and unsafe locations |
| LOCK-4 | Input reused | Same bytes preserve the inventory/bindings; any manifest/lock byte change invalidates reuse; no re-resolution |
| LOCK-5 | Result consumed | Declared checksums are syntax only; neither artifact integrity, complete dependency graph nor installation approval is asserted |

## Supported subset and limits

npm supports package-lock lockfileVersion 3, canonical registry.npmjs.org tarball
locations and one canonical SHA-512 SRI value per package. Cargo supports lock
versions 3/4 and the canonical crates.io registry index source, SHA-256 hex
checksums and one local root matching Cargo.toml. Workspaces, git/path/mirror
sources and unsupported legacy forms fail closed. Each input is at most 2 MiB.
All present entries are inspected rather than filtering out optional/dev packages;
manifest/target/feature/edge resolution completeness is NOT proven by that fact.

No schema-per-tenant/product code, resources, deployment, cost, migration, flags
or global IDs. Synthetic fixtures and negative tests verify formats, provenance
syntax and input binding. The existing read-only dependency CI discovers these
tests; no workflow/package change is required. No live package-manager, registry
or artifact call occurs. Safe complete resolution, authoritative metadata and
integrity comparison, evidence/clock policy and install-path enforcement remain
later #21 integration work. Package changes stay blocked.
