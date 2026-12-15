# Rust crates

Platform-independent domain and rules code. Workspace and module boundaries follow E01-M01-02. Create crates only when needed.

## Proposed workspace skeleton

This is a design map for [ADR 0002](../docs/adr/0002-backend-boundaries.md), not an
active Cargo workspace or a request to create empty directories. Names below
describe roles from the blueprint; actual members appear only when needed.

```text
Cargo.toml          workspace root, activated with its first real members
apps/api/           outer Worker crate and composition root at technical proof
crates/domain/      pure models, use cases and minimal consumer-owned ports
crates/rules/       pure calculation library only when rule calculations exist
```

The current repository has boundary READMEs and planning, not Rust manifests or
library implementations. The first technical proof activates only its required
members after the dependency gate. No per-domain/per-layer crates, generic
adapter framework or future rules module is scaffolded for completeness.

## Allowed dependencies

Pure core models/use cases cannot import HTTP/router, Cloudflare/Worker,
database-client or Neon/provider APIs. Consumer-owned ports are implemented by
outer adapters, wired by apps/api. Rules expose their own pure inputs/results;
they do not import their consuming core. Domain calls use explicit public
contracts with acyclic dependencies. The ADR is the authority for boundary and
communication details; it is proposed until owner acceptance.

## Verification goals

Keep native pure tests independently selectable from the Worker WASM build and
local runtime test. Do not claim those commands or architecture checks already
work before code/tooling exists. Import/cycle enforcement follows M03-02; the
actual Worker must build/run on its supported target. A pure rules-library WASM
check is one-off when that library exists, per approved YAGNI scope. No dependency
installation or build is performed by this design task.
