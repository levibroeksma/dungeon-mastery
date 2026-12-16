# Pure Rust crate scope

For work in `crates/`, apply root controls and read the local [README](README.md).
For Rust changes, read [shared standards](../docs/contributing/coding-standards.md)
and [Rust conventions](../docs/contributing/rust-standards.md).
When the task changes a cross-language contract, read both affected scope chains.

Use [backend boundaries](../docs/adr/0002-backend-boundaries.md) for the affected
crate/port. Pure models/use cases cannot import HTTP, Worker, database-client or
Neon/provider APIs. Consumer-owned ports are implemented outside the pure core;
rules expose pure inputs/results without importing their consuming domain.
Keep public dependencies acyclic; create a crate only for an actual need.

When tooling exists, keep native pure tests separately runnable from the
outer Worker's WASM/runtime checks. A rules-library WASM check is one-off when that
library exists, per YAGNI; the actual Worker still needs its target proof. Do not
claim manifests, commands or enforcement before they exist. Tenant/campaign
changes load the [data invariant source](../docs/adr/data-tenant-isolation.md).
