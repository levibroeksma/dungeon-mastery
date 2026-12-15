# API

Rust Cloudflare Workers entrypoint and composition root. Keep provider-specific transport and bindings outside pure domain logic. The actual framework follows the technical proof.

## Boundary design

[ADR 0002](../../docs/adr/0002-backend-boundaries.md) proposes the backend
dependency and runtime boundaries. This directory owns the outer Worker HTTP
adapter, provider-specific configuration/bindings and composition root. Wire
concrete implementations into ports owned by the pure consuming use cases.
Keep transport DTO parsing/error mapping here and business invariants in the
pure core; do not expose Worker, database or HTTP types in core contracts.

Provider adapters can start as necessary modules here; separate crates require
actual target/reuse evidence. No framework, adapter or empty module is created
by this README. API/DB/auth choices and exact package versions await the gated
technical proofs rather than being selected from an earlier suggestion.

## Verification boundary

Native pure-core tests are separate from this application's Worker target build
and local runtime smoke test. All are needed once the technical proof exists;
native success alone is not Worker proof. No build command, bindings or running
service is claimed yet. See the ADR's verification matrix and
[the task specification](../../docs/specifications/e01-m01-02.md).
