# ADR pending — Data classes and tenant/campaign isolation

ID: pending
Status: Proposed. Task: E01-M01-04 / #6. Date: 2026-12-15 (UTC).
Specification: [coding standards and invariants](../specifications/e01-m01-04.md).
Decision evidence: owner review/merge of this proposal remains pending.

## Context and options

The blueprint requires shared tenant-bound tables for MVP and server-verified
identity/membership context. A database schema alone is not authorization.
[Backend boundaries](0002-backend-boundaries.md) isolate provider code; the
[standards](../contributing/coding-standards.md) define language/contracts/time
conventions. This ADR supplies data/access invariants, not an implemented schema.

| Option | Consequence |
| --- | --- |
| Trust browser filters/client tenant IDs | Direct calls can cross boundaries; rejected |
| Provision a schema per tenant now | Adds routing/provisioning/migration work outside approved MVP; a schema alone still does not authorize |
| Shared tenant-bound tables with explicit verified scope | Matches the approved MVP; needs negative access/query/adapter proof before real data use |

## Proposed decision and data classes

Use shared tenant-bound tables with explicit server-verified context and default
deny. There is no schema-per-tenant provisioning in this foundation or MVP.
Classify each actual record before its feature/schema is implemented:

| Class | Ownership / access invariant |
| --- | --- |
| Shared reference | Deliberately approved shared reference content, separate from private account/campaign records; shared does not imply anonymous write access |
| Platform | Account/platform administration data; authorization is explicit, not universal access for campaign members or a client-supplied admin flag |
| Tenant/campaign | Private owned data scoped by verified tenant membership and, where applicable, campaign access and record visibility |

Do not promote custom campaign content or hidden notes into global reference
content for reuse. Account-vs-campaign ownership of reusable templates remains
its later specified feature decision. No new sharing capability, catalogue,
subscription model, role matrix or content/licensing dataset is created here.

## Context and scope-preserving access

An authenticated principal is verified server-side; tenant/campaign selection
from a path/header/body is a request, never authority. Validate membership and
resource relationship before obtaining a scoped context for a use case. Do not
expose arbitrary client IDs as trusted context, even on background/import paths.
Missing/invalid context, unknown membership or incompatible ownership denies
access. Platform operations use a separate explicit authorization decision.

Ports accept the scope they need; storage adapters preserve it in queries and
writes. A global find-by-id followed only by a frontend filter is insufficient.
Every read, list/search, create, update/delete and relationship operation must
retain tenant/campaign constraints. A successful authentication alone never
implies access to all rows. Writes cannot reparent a record or reference a
foreign tenant/campaign object using an identifier alone. Affected-row/conflict
handling must not turn an out-of-scope write into success.

Hidden notes and restricted fields are projected through the authorized server
response, not downloaded to the browser and hidden with CSS. Counts, search
results, error details and future caches/jobs must preserve the same scope;
use a cache only for a demonstrated need with its access context represented.
No cache/job framework is added here. Apply these rules to direct API calls as
well as UI paths, including later permitted functional game-rule overrides.

## Enforcement and time boundaries

Pure use cases own access/business policy; adapters implement scoped persistence
and transport maps approved response/error models. Use parameterized SQL and
explicit scope constraints. Database constraints and row-level security can
reinforce the policy; exact RLS/role/connection mechanisms require the M05 proof
and cannot be assumed effective from this ADR. Do not interpolate untrusted SQL
or schema identifiers, or assume a provider's authentication grants row access.

Use the real system clock for UTC registration/created/updated timestamps as
specified in the standards. Tenant-supplied event time is distinct from system
registration time. No timestamp is an access-control boundary, and timestamp
precision/order does not prove concurrency safety; actual conflicting writes
need their specified concurrency behavior when implemented. No migration,
trigger, audit trail or session history implementation is selected here.

## Required verification before implementation acceptance

| Scenario | Required observable result / later proof |
| --- | --- |
| Tenant A requests Tenant B's known record ID | Denied without private payload/existence leakage; direct API and adapter test |
| Same tenant, unauthorized campaign | cross-campaign access denied; membership alone is insufficient |
| Missing/forged tenant or campaign context | default deny; client identifiers do not construct verified context |
| Authorized list/search includes foreign or hidden rows | No cross-tenant/cross-campaign rows, hidden fields or leaking counts; scoped query and response tests |
| create references a foreign parent | Rejected even if parent ID exists; relationship/adapter test |
| update/delete uses a foreign ID or attempts reparenting | No out-of-scope mutation or false success; verify affected rows and persisted scope |
| Player requests hidden notes through direct endpoint | Restricted fields absent server-side; browser hiding cannot satisfy the test |
| Platform/shared reference write attempted by ordinary member | Explicit policy enforced; no implicit global privilege |
| Functional override or disabled UI/feature flag | Access/security invariants remain enforced |
| Two synthetic clock instants surround a valid mutation | Creation time preserved, update time real UTC, event/registration times distinguished |

These are concrete future acceptance cases, not runtime tests executed by this
prose PR. Use synthetic tenants/campaigns/roles and deterministic clocks. M03
provides test commands/architecture enforcement; M05 provides real DB/Worker
adapter evidence after M04 dependency validation. No real credentials/data,
new package, service, schema, deployment or paid resource is needed here.

## Consequences and open questions

Data classes and access context have one explicit contract; every effect path
must preserve scope. The cost is tests at policy, transport and adapter layers;
pure tests alone cannot prove SQL/provider isolation. Provider/RLS enforcement,
concrete tables/keys, role matrix, template ownership and concurrent-write
protocols remain their scoped implementation tasks. No unresolved choice permits
relaxing default denial, tenant/campaign constraints or hidden-data projection.

Supersedes / superseded by: None. Use the stable path; CI assigns the final ID.
