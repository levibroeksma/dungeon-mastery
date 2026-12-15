# ADR 0002 — Pure backend core and outer Worker adapters

Status: Proposed. Date: 2026-12-15 (UTC). Task: E01-M01-02 / #4.
Specification: [backend boundaries](../specifications/e01-m01-02.md).

## Context

The [blueprint §4.2](../planning/dnd-dm-tool-project-blueprint.md) calls for a
modular monolith with a hexagonal Rust backend. Cloudflare Workers, PostgreSQL
and possible Neon integrations must not become dependencies of business rules.
Native tests must remain independent of the Worker runtime. The task says
"design now"; the [approved scope notes](../planning/approved-scope-notes.md)
require necessary modules only and defer providers to technical proof.

## Options

| Option | Benefit | Cost / limitation |
| --- | --- | --- |
| One Worker crate with internal pure modules | Minimal initial crate count | Pure/native boundary relies on module discipline inside a provider crate |
| A pure backend library and outer Worker crate when proof starts | Compile-time provider separation and independently selected native tests | Requires explicit contracts and mappings at the outer boundary |
| A crate per domain/layer/adapter immediately | More independently named units | Creates unneeded modules and coordination before concrete use cases exist |

## Decision and reasoning

Propose the second option: a pure backend core plus an outer Worker application,
within one Cargo workspace once real members are needed. Keep per-domain models,
use cases and their minimal ports cohesive inside the pure core; do not create
a separate crate for every conceptual layer. A pure rules-library boundary is
planned, but its crate/code is introduced only when actual rule calculations
are implemented. No rules engine or business feature is built in this task.

The [workspace skeleton](../../crates/README.md) records those roles. No Cargo
manifest or empty crate is added now. The first real technical proof activates
the minimum workspace members after dependency validation. This distinguishes
an agreed boundary from fabricated build evidence or future-only scaffolding.

Decision evidence: pending owner review/merge of this task's PR. This proposal
does not replace the already accepted stack or branch-lifecycle decisions.

## Compile-time boundaries

Arrows below mean **compile-time dependency**, not runtime call direction.
The dashed rules dependency is introduced only when that library is needed.
Outer adapters can initially be modules of apps/api; a separate adapter crate
requires a concrete reuse/target need rather than an empty directory.

```mermaid
flowchart LR
  Worker["apps/api: HTTP + composition root"] --> Core["crates/domain: models, use cases, ports"]
  Worker --> Adapter["outer provider adapter"]
  Adapter --> Core
  Adapter --> Provider["provider client / SDK"]
  Core -.-> Rules["crates/rules: when calculations exist"]
```

| Boundary | Allowed dependency / responsibility | Forbidden dependency / responsibility |
| --- | --- | --- |
| Domain models / invariants | Standard library and pure domain values | Worker bindings, HTTP/router types, SQL/client libraries, Neon APIs, ambient provider state |
| Use cases / consuming ports | Domain public contracts, small effect interfaces, pure rules when needed | Concrete database/HTTP/auth provider implementations or transport status codes |
| Pure rules library | Its own pure inputs/results and required pure logic | Core/Worker imports, storage, network, provider/runtime assumptions |
| Outer adapters | Implement the consumer's port; map provider data/errors | Owning or duplicating core business invariants |
| Worker HTTP / composition root | Parse transport inputs, map DTOs/errors, obtain verified context, wire concrete adapters | Reimplementing business workflows or moving provider types into core contracts |

For example, worker, SQLx and tokio-postgres types cannot appear in the pure
core's public signatures or dependencies. A target feature must not silently
pull a provider into that core. Exact packages/features/versions are not chosen
here; M04-02/03 and M05-02/03 validate them before installation and target use.

## Runtime calls and port ownership

The next diagram is a **runtime call flow**. Calling a port does not introduce
a core-to-concrete-adapter compile-time dependency.

```mermaid
flowchart LR
  Request["HTTP request"] --> HTTP["Worker transport adapter"]
  HTTP --> UseCase["pure use case"]
  UseCase --> Port["consumer-owned port"]
  Port --> Adapter["injected outer implementation"]
  Adapter --> External["external system"]
```

A use case owns only the port operations it actually consumes. Its outer
implementation is selected in the Worker composition root; native tests supply
a deterministic fake where an effect is needed. Do not add a generic repository
framework, service locator, event bus or port for every conceivable dependency.
Pure calculations need no I/O port. A clock/context input or port is introduced
only for a real use case, not as speculative infrastructure.

HTTP parsing/serialization and transport error mapping stay outside the core.
Use cases return typed domain/application results and errors rather than HTTP
responses or database exceptions. Provider failures are mapped at their boundary;
security/domain invariants retain a single authoritative core implementation.

## Domain communication

- Keep domain internals private. A caller uses another domain's explicit public
  contract rather than importing its storage model or private modules.
- Use a public pure call for a real acyclic dependency, or an explicit pure
  use-case orchestrator when a workflow spans domains. Do not coordinate business
  work through HTTP handlers, provider adapters or another domain's tables.
- Reject dependency cycles. Extract only a genuinely shared value/contract when
  concrete consumers justify it; do not create a catch-all shared domain crate.
- Rules remain provider-independent and do not import the consuming core, which
  maps its models to pure rule inputs/results. This avoids a core/rules cycle.
- Verified identity, membership and tenant/campaign context come from server-side
  validation, not a client-supplied identifier treated as authority. Later use
  cases enforce their business/access invariants through the appropriate port
  or verified context; no authentication product feature is implemented here.

## Verification goals and consequences

| Goal | Scope / proof | Timing |
| --- | --- | --- |
| Native core tests | Pure values/use cases on the host; synthetic inputs/fakes; no Worker process, cloud credential or Neon branch | M03-01 and first relevant proof/code |
| Worker target build | Actual Worker crate built for the SDK's supported WASM target after gated installation | M05-02, M04-03, M03-04 |
| Local Worker runtime | Local health/technical proof and valid bindings; build success alone is insufficient | M05-02 and M03-04 |
| Architecture enforcement | Forbidden provider imports and cycles fail an executable gate with negative fixtures | M03-02; not claimed implemented here |
| Pure rules WASM compatibility | One-off check when the rules library actually exists | Later rules work; no continuous rules WASM gate now |

Use explicit package selection for native versus Worker goals. Workspace native
defaults must not accidentally require the provider crate. Exact package names,
commands, toolchain and target invocation become verified setup in the later
tasks; no cargo/WASM/runtime command is claimed working by this document.

The extra boundary makes mappings and port ownership explicit while permitting
provider replacement. Its cost is maintaining small contracts and testing the
outer adapters separately; native tests cannot establish Worker compatibility.
The current PR only checks documentation assertions, links and scoped changes.

## Open questions and follow-up

API routing/framework, database/auth adapter, concrete features/versions and
runtime/connection behavior remain the M05 technical proofs, with M04 validation
first. They do not block this provider-independent boundary design. No final
Axum/SQLx/Neon Auth choice, schema-per-tenant provisioning, production account,
paid resource or deploy is introduced. Revisit the workspace split only with
evidence from those proofs and an explicit accepted decision.

Supersedes / superseded by: None.
