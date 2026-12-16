# Environment and budget boundaries

Use this matrix when planning local/provider infrastructure or requesting a
remote proof. Design status: proposed in the
[environment ADR](../adr/environment-budget-boundaries.md), under
[#24](https://github.com/levibroeksma/dungeon-mastery/issues/24). Follow root
[AGENTS](../../AGENTS.md), [scope notes](../planning/approved-scope-notes.md),
[dependency policy](../supply-chain/dependency-policy.md) and the
[release procedure](../contributing/releases.md), accepted by owner merge
[#65](https://github.com/levibroeksma/dungeon-mastery/pull/65). No resource or deployment is
created/authorized by this document; account-specific evidence remains unknown.

## Environment matrix

| Role | Access and data | Secrets / database | Resources and trigger |
| --- | --- | --- | --- |
| Local development | Developer-only by default; synthetic data. A requested authenticated Codex preview follows Cloud runtime rules and remains a local process, not deployed acceptance | Local-only DB/fixtures when needed; no production secrets or permanent Neon branch | Existing provided tools/checks; new tools/containers must pass their gate. No provider provisioning |
| Deployed development | Owner/explicitly authorized testers only, synthetic data. Protect frontend, API and alternate/direct origins; no public database-backed app | Separate development runtime/DB credentials, least privilege; one permanent development Neon branch in the intended project | Only after account inventory, protection capability/design and cost evidence plus explicit provisioning/deployment authorization. Test and acceptance occur here at the exact revision |
| Production, planned | Access/security model needs its own accepted proof; production data excluded from agent/test context | Separate production runtime/DB credentials; second permanent Neon branch only when actually required | Initially absent. Accepted release evidence plus separate owner authorization and M05 deployment/recovery proof are prerequisites; main merge alone does not provision/deploy |

Do not create separate T/A/staging hosting. At most one intended Neon project and
two permanent branches; an existing/default branch counts. Inventory existing
resources and map their roles before creating anything. Never delete a default
branch automatically to meet a quota. Temporary branches are off by default;
#29 must prove necessity, available quota, cleanup and owner authorization first.

Use synthetic/nonproduction data for local/development proofs; never clone
production data into an agent-accessible development or temporary branch.
Keep DB connections server-side. Frontend bundles receive no DB credential,
deploy token or unrestricted secret. Use provider runtime secrets and scoped CI
environment secrets only when needed; keep local secrets ignored. Separate dev
and production credentials/roles; distinguish runtime access from migration and
provisioning privileges. Do not invent a credential service or broaden ordinary
agent GitHub rights. Do not put secrets, invoices or private account IDs in Git.

## Private development proof before exposure

Prefer verified provider-native protection already available to the account.
Record the chosen mechanism and its scope without credentials. Before any real
remote readiness claim, demonstrate unauthenticated denial for web **and API**,
including preview aliases, direct Worker origins and custom-domain bypass paths.
Prove an authorized user can exercise the intended synthetic flow and that DB
credentials are absent from browser output. A private frontend alone is not API
protection. A secret URL, permissive CORS or an untested toggle is not proof.

Verify account protection capability and the route plan before requesting any
provisioning. If enforcement cannot be tested before application deployment,
request a separate minimal synthetic **no-DB** access probe with explicit owner
resource/deployment permission. Prove denial on every entry path before binding
or exposing a database-backed app. This is a proposed sequencing rule, not
permission to deploy a probe or to rely on an untested protection toggle.

Record deployed commit, account/environment role, access result and synthetic
integration/acceptance evidence. Missing private access, unknown deployed revision
or unavailable account capability blocks remote readiness. Keep local/simulated
proof explicitly partial. Do not fall back to a public preview, add an auth service
or upgrade a plan without a separate accepted decision/authorization.

## Account and budget evidence — open

As of this proposal, no authenticated account plan/billing/usage evidence was
obtained. The following are **unknown**, not free-tier assumptions. Obtain a
read-only provider/account view or owner-verified nonsecret summary before the
affected operation. Record observation time, source and verification limits;
keep sensitive billing/account details out of public PRs/issues.

| Required evidence | Current state / consequence |
| --- | --- |
| Cloudflare actual plan and availability/limits of Worker, frontend hosting and access protection | Unknown; no claim of free/protected deployment capacity |
| Cloudflare usage, billing cycle, relevant request/CPU/storage/transfer and protection-seat limits | Unknown; no remote load/provisioning proof or guessed allowance |
| Neon actual plan, intended project, existing/default branch roles and branch quota | Unknown; do not create a project/branch or assume two fit the account |
| Neon compute/autoscaling, idle behavior, storage/connections/transfer, retention/recovery and current usage | Unknown; later proof must cover the selected runtime and recovery need |
| Existing GitHub Actions runner/usage/storage allowances affecting proposed new workflows | Unknown; no new paid/larger runner or remote resource job authorized by this matrix; existing foundation checks retain their current authorization |
| Currency/billing period, owner-approved project ceiling, allowed services and alert recipients/thresholds | Unknown; no new spend authorized. This is a permission limit, not a measured zero bill or provider hard cap |
| Actual alerts, hard quota/cap/overage behavior and response/stop procedure | Unknown; an email alert does not prove spend prevention. Verify what each control enforces before relying on it |

Do not derive account facts from public pricing, a generic free-plan label,
repository visibility, another account or a network allowlist. Do not copy a
private invoice/screenshot into this repository. Missing fields block affected
cloud/spend actions rather than silently granting an exception. No universal
percentage threshold or monthly amount is invented here; choose and approve
those values from actual plan/usage and verify the resulting alert controls.
If a plan permits charges beyond a bounded owner ceiling and no enforcing control
is proved, stop that proposed action. Return the concrete exposure and response/
stop procedure for a new owner decision or choose a bounded alternative. A generic
design approval or an alert never grants unbounded paid overage permission.

## Minimal configuration and review sequence

1. Complete account/resource/access/budget inventory read-only. Record unknowns
   and the smallest actual technical-proof need; do not install tooling to inspect
   an account ahead of the dependency gate.
2. Describe the exact resource/branch/action, expected quota/cost impact, secrets,
   protection, trigger, cleanup/recovery and owner authorization. A design PR or
   green CI is not apply/deploy consent, even for a supposedly free resource.
3. When authorized and needed, add only real application/provider configuration
   and migrations to Git. Keep credentials/state outside version control. A manual
   owner bootstrap needs redacted settings/evidence; do not claim it is IaC.
4. Separate plan/review from any later apply/deploy. Recheck actual account/cost
   evidence at that boundary. #27 evaluates OpenTofu only when provider coverage,
   state/secret controls and tool provenance justify it; full IaC and Kubernetes
   are not part of this proposal.
5. Record actual access/usage/cleanup outcomes after a permitted proof. #30 owns
   deployment controls, usage response and recovery; this matrix is not their
   implementation. Keep full #24 open while its account/design evidence is absent.
   Later live protection/recovery tests gate remote readiness; they do not require
   provisioning merely to accept this design/account inventory.
