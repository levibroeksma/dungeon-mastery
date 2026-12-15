# Coding standards and invariants

This is the single conventions entry point for Rust and Vue/TypeScript.
Task/specification: [E01-M01-04](../specifications/e01-m01-04.md). The rules are
proposed for owner acceptance through this task's PR. Follow the accepted
[backend boundaries](../adr/0002-backend-boundaries.md),
[frontend boundaries](../adr/frontend-architecture.md) and
[approved scope notes](../planning/approved-scope-notes.md). Tenant/data invariants
are authoritative in the [data-isolation ADR](../adr/data-tenant-isolation.md),
not copied into independent agent/language rule files.

## Responsibilities, abstraction and reuse

- Separation of Concerns: transport parses/maps, use cases orchestrate, domain
  logic owns invariants, adapters perform effects. Provider SDK/storage types
  stay outside pure contracts. A function has one primary responsibility; a
  module groups a cohesive domain/technical capability.
- SOLID is guidance for actual change: depend on the smallest consumer-owned
  port needed for an effect; keep interfaces cohesive and implementations
  substitutable under the same observable contract. No interface per function
  or speculative hierarchy to satisfy an acronym.
- KISS and YAGNI: choose the simplest implementation for approved acceptance
  criteria. Add no empty crates, generic repository/event frameworks, global
  state platform or future-only abstractions. New dependencies still need the
  pre-install registry/existence/48-hour/transitive gate.
- Pragmatic DRY: share the same responsibility, not coincidentally similar text.
  Rule of Three: one or two equivalent UI interactions may remain local; the
  third equivalent interaction requires shared reuse. Three labeled input
  controls can justify one primitive; visually similar cards with different
  behavior do not justify a universal configurable card.
- Centralize security, contracts, shared types and business invariants before
  a third copy risks drift. Two handlers needing the same membership check
  use one authoritative policy; the browser does not fork Rust rule calculations.
  A generic progress bar has display inputs; character-specific HP logic stays
  in its domain. Link the source rather than maintaining duplicate rule lists.

## Language and naming conventions

Rust uses idiomatic snake_case functions/modules and PascalCase types/variants;
keep domain names precise. Model expected failures with typed Result values and
explicit error enums; use Option for real absence rather than a magic value.
Propagate/map errors at the responsible boundary. Do not unwrap/expect external
input or routine provider errors into panics. A proven invariant/panic exception
needs a reason and focused test; assertions in tests are different from user
input handling. Use ownership/borrowing deliberately; clone only when needed.
Formatting/lint commands and exact toolchain belong to gated setup/M03 tasks.

TypeScript uses strict: true when initialized. Use PascalCase component/type
names and camelCase functions/values; names express domain meaning. Type props,
events and public interfaces. External input starts as unknown and is narrowed
through authoritative validation. Avoid any, unchecked assertions, non-null
assertions and suppressed type errors as substitutes for missing contracts.
An unavoidable external typing gap needs a narrow adapter and documented/tested
conversion, not weakened project-wide strictness. Keep domain UI local; pages
compose public interfaces and generic design-system components stay domain-free.

## Contracts, validation and errors

The API contract has one authoritative definition when implemented; Rust/TS
representations must be derived or contract-tested against it. Do not invent a
second hand-maintained DTO/schema or choose a generator/package in this task.
Transport validation establishes shape/size/encoding; domain constructors/use
cases enforce semantic/business invariants; adapters map persistence/provider
representations. A DB constraint may reinforce an invariant without becoming
its only application definition. Public API and DB rows are distinct models.

Frontend validation provides timely feedback; it is not authorization or the
sole semantic check. Every server entry point, including direct API calls,
uses the same authoritative validation/access policy. Use typed error outcomes
for expected invalid input, access denial, missing resources and conflicts;
retain internal diagnostic context safely and map it once at the transport
boundary. User-facing errors are plain English and do not reveal provider
traces, SQL, tokens, hidden resources or another tenant's existence. Exact public
error codes/status mapping is specified with the actual API contract.

## Time, logging and test data

Use a real runtime UTC clock for system timestamps, injectable/fixed only in
explicit synthetic tests. Do not substitute a guessed date, a hardcoded now or
client-supplied time for server registration time. Persist timezone-aware instants
and serialize explicit UTC/offsets at boundaries; format local time only for UI.
Capture one system instant for a logical write where consistency requires it.
created_at is set on creation and preserved on update; updated_at changes for
an actual persisted mutation, not every read. No particular DB trigger/clock
package is selected. Define client event time separately from recorded_at when
needed; do not rewrite an immutable event to simulate new system history.

Use simple structured logs with operation/outcome and a safe correlation ID
when present. Do not log secrets, tokens, credentials, raw request bodies,
hidden notes, production personal data or unrestricted provider exceptions.
Redact/allowlist fields before logging; user-visible errors never include stack
traces. Audit trails and session history are separate responsibilities, not an
extra log/dashboard platform in this task. Tests use deterministic synthetic
fixtures; never copy production tenant data into agent/test environments.

## Complexity and documentation review

Directional bounds: functions have one primary responsibility; modules have a
cohesive owner; a new branch/state needs observable acceptance and a relevant
case in the behavioral tests. Mixed transport/domain/storage logic, nested
conditions that obscure an invariant, or a function that cannot be explained
as one cohesive operation trigger review/refactoring. Prefer named concepts,
guard clauses and small pure decisions when they clarify behavior. Do not split
code into artificial fragments merely to lower a number.

Function/file size, cyclomatic complexity and duplication are basic review
signals. No arbitrary hard LOC or cyclomatic thresholds are imposed without
representative code and measured evidence. M03-02 establishes basic tooling and
proposes justified limits/exceptions from real code; no advanced metric gate,
continuous benchmark or dashboard is added here. Record a concrete reason when
a cohesive function legitimately retains complexity and test its branches.

Document public contracts, invariants and surprising tradeoffs where they live;
comments explain why, not a paraphrase of each line. Keep module READMEs truthful
about commands actually verified. Use a specification before code, Red–Green–
Refactor for behavior and concrete assertions for prose/configuration. Run the
smallest meaningful checks; never hide a failure by weakening assertions or
claim unimplemented Rust/TS/DB tests have run. PRs record scope, actual evidence,
limits and human review; only the owner merges.

## Functional overrides and security exceptions

A functional override is a specified domain capability, not a hidden bypass.
For example, a later permitted manual game-rule adjustment records its original
and effective values/reason when that feature is specified; it still enforces
verified membership, tenant/campaign scope and hidden-data permissions. This
example creates no override UI, schema or audit subsystem now.

A security exception needs explicit owner approval before implementation:
state the invariant at risk, smallest affected scope, reason, compensating
controls, negative tests, owner and expiry/removal condition in the linked
specification/ADR/PR. A normal functional override or feature flag does not grant
that exception. Default deny while authorization/context is missing or evidence
is unresolved. Urgent dependency exceptions do not silently waive the existing
pre-install gate. Keep checks and credentials intact; surface the concrete
blocking decision rather than silently accepting broader access.
