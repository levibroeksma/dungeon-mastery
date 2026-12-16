# API scope

Applies only within `apps/api/`; inherit root controls. Read the local [README](README.md),
[shared standards](../../docs/contributing/coding-standards.md) and
[Rust conventions](../../docs/contributing/rust-standards.md) for Rust work.
No TypeScript/Vue rules are needed unless the task also changes web/contract code.

This scope owns Worker HTTP transport, provider bindings and composition. Use
[backend boundaries](../../docs/adr/0002-backend-boundaries.md) for the affected
adapter/port contract. Keep provider/HTTP/DB types outside the pure core; wire
concrete adapters into consumer-owned ports. Load
[data isolation](../../docs/adr/data-tenant-isolation.md) when access/data scope changes.

Verify the actual Worker target build and local runtime when implemented; native
core success alone is not Worker proof. No framework/build command or running
service exists merely because a README lists goals. Packages and scaffolding
still wait for the full gate; create only what the current proof needs.
