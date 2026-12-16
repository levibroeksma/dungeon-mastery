# ADR pending — Minimal environments with account-evidence gates

ID: pending

Status: Proposed. Date: 2026-12-16 UTC. Task: E01-M05-01 / #24.
Specification: [environment boundaries](../specifications/e01-m05-01.md).
Owner acceptance pending; account/remote evidence is not yet available.

## Context and options

The approved MVP has local development, private deployed development and planned
production. Test and acceptance are process phases in deployed development.
Actual Neon/Cloudflare plan allowances, protection support and budget controls
have not been verified. A public pricing page or reachable provider cannot prove
the user's account entitlements or authorize new resources.

| Option | Benefit | Cost / limitation |
| --- | --- | --- |
| Provision development/production/staging immediately | Many ready endpoints | Adds unapproved resources/cost, exceeds the approved environment model and can expose data |
| Install full IaC/provider automation now | Broad potential automation | Tool/provider/state lifecycle before a concrete proof, additional supply-chain burden |
| Prepare minimal configuration and block cloud actions until account/access/budget proof | Fits current foundation; unknowns remain visible | Remote proof waits for actual account evidence and explicit authorization |

## Proposed decision

Choose the third option. The [environment matrix](../infra/environments.md)
is the operational source for access, resource triggers, account evidence and
stop conditions. Follow the existing backend/provider boundary and release rules;
this decision neither replaces authentication design nor provisions anything.

Keep one Neon project with at most two permanent branches. Do not create a
permanent branch for local development or separate test/acceptance hosting.
Production is a planned role, not a resource to create now. Existing defaults
count toward the limit; account inventory must precede any creation/deletion.

Prefer the account's verified provider-native protection for all deployed web/API
routes. Do not assume it is available, free or sufficient: alternative/direct
origins and API access require actual negative tests. Missing protection blocks
exposure; it does not authorize a new auth service or paid upgrade.

Use small versioned application/provider manifests and SQL migrations when the
corresponding technical proof needs them. Keep credentials and runtime state out
of Git. An initial provider-console operation, if separately authorized, needs a
redacted settings/owner-action record; it is not reproducible IaC by itself.
Defer OpenTofu until verified provider coverage, state/secret handling, immutable
tool provenance and a concrete repeatable resource need justify it in #27.
No Kubernetes, empty state backend, bespoke provisioner or tool install now.

## Consequences and verification

Local checks can proceed independently. Remote provisioning/deployment remains
blocked by missing account, access, budget and owner authorization evidence.
An alert is not a spend cap, an approved design is not apply permission, and a
merge to main is not a deployment trigger. The existing owner-only merge and
pre-install dependency rules remain authoritative.

Verify the matrix with synthetic boundary scenarios, not real billable actions.
Unknown account fields intentionally remain open; no numeric quota, zero bill,
private route enforcement, backup/restore or deployed acceptance is claimed.
This proposal creates no resource, workflow, package, secret, cost or deployment.

Open questions: the read-only account/design evidence fields in the matrix;
full #24 remains open until those are verified. Actual private route and recovery
proof belongs to later M05 execution, not a requirement to provision first. Decision evidence: pending owner review/merge.
Supersedes / superseded by: None. ID stays pending for merged main CI allocation.
