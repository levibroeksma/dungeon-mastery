# Pure Rust crate scope

Applies only within `crates/`; inherit root controls. Read the local [README](README.md),
[shared standards](../docs/contributing/coding-standards.md) and
[Rust conventions](../docs/contributing/rust-standards.md). Do not load web rules
unless changing a cross-language contract.

Use [backend boundaries](../docs/adr/0002-backend-boundaries.md) for the affected
crate/port. Pure models/use cases cannot import HTTP, Worker, database-client or
Neon/provider APIs. Consumer-owned ports are implemented outside the pure core;
rules expose pure inputs/results without importing their consuming domain.
Keep public dependencies acyclic; create a crate only for an actual need.

Keep native pure tests separately runnable from the outer Worker's WASM/runtime
checks once tooling exists. A rules-library WASM check is one-off when that
library exists, per YAGNI; the actual Worker still needs its target proof. Do not
claim manifests, commands or enforcement before they exist. Tenant/campaign
changes load the [data invariant source](../docs/adr/data-tenant-isolation.md).
