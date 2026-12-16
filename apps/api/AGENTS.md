# API scope

For work in `apps/api/`, apply root controls and read the local [README](README.md).
For Rust changes, read [shared standards](../../docs/contributing/coding-standards.md)
and [Rust conventions](../../docs/contributing/rust-standards.md).
When the task also changes web/contract code, read that affected scope too.

This scope owns Worker HTTP transport, provider bindings and composition. Use
[backend boundaries](../../docs/adr/0002-backend-boundaries.md) for the affected
adapter/port contract. Keep provider/HTTP/DB types outside the pure core; wire
concrete adapters into consumer-owned ports. Load
[data isolation](../../docs/adr/data-tenant-isolation.md) when access/data scope changes.

When Worker tooling exists, verify its target build and local runtime. Report
native core tests separately; they do not prove Worker behavior. Choose commands
from actual files and tooling, not future goals in a README. Packages and scaffolding
still wait for the full gate; create only what the current proof needs.
