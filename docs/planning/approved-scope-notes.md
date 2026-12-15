# Approved scope notes — planning precedence

The project blueprint and epic roadmaps are preserved as reference snapshots. The following later agreed YAGNI decisions narrow their scope; reconcile them into task specifications before assigning implementation. Do not treat unresolved details as permission to expand scope.

- Epic 1: simple feature flags only; basic automated complexity/duplication checks, no advanced thresholds yet; minimal infrastructure configuration, not full IaC; short PR evidence and simple logs, no reporting dashboard; basic performance checks around first sessions, no continuous benchmarks yet; defer continuous WASM checks for the rules engine, do a one-off check when it exists (the actual Rust Worker still must build and run on its target); core document templates only.
- Epic 2: reuse the technical proof as the real application skeleton, not a separate demo; build the design system just in time.
- Epic 3: simple backend rate limits and invite-only registration, no standalone abuse service. Account lifecycle should have a basic deactivation and practical deletion procedure; defer full self-service export UI, not necessary handling of data requests.
- Epic 4: common core calculations, manual handling for exceptions, no comprehensive rules simulator.
- Epic 5: no real-time collaborative conflict-resolution system; keep updates simple with a clear warning for conflicting changes; no silent overwrites.
- Epic 6: reuse monster templates within the appropriate account/campaign scope, not across unrelated accounts in MVP. Exact account-vs-campaign scope to be specified. Encounter preparation deferred.
- Epic 7: basic text/date filtering; advanced search and automatic session summaries deferred.
- Epic 8: successful validation within own campaign is sufficient; a second pilot is optional.

Account credentials: E01-M01-07 is a mandatory P0 prerequisite before the first commit or GitHub project mutation. Repository naming, exact verified commit identity and cloud credential availability remain to be confirmed.

## Approved branch lifecycle decision — 2026-12-15

PRs target persistent integration branches only: `main` during bootstrap,
`develop` for normal work once introduced/protected, and `main` for releases.
No temporary work branch may be a PR base; dependent implementation waits for
the prerequisite's human merge. Enable automatic deletion of merged work heads
and protect persistent `main`/`develop` from deletion. Owner review and merge
remain mandatory; automatic cleanup does not authorize auto-merge.
The owner also requires an up-to-date PR branch before merging: configure strict
required status checks (initially the existing Project identity check), update
the work branch against its persistent target and rerun checks before merge.

[ADR 0001](../adr/0001-persistent-pr-bases.md) is the authoritative procedure,
including owner settings, verified state and recovery of the bootstrap review.
It supersedes earlier instructions to stack PR #2 on PR #1's temporary branch
and retarget it after merge. No extra integration branch or service is added.

## Owner decision — identifiers assigned by CI

New locally allocated identifiers that could collide across parallel branches
remain pending until CI assigns them from merged history. Applies to ADRs and
future namespaces with the same risk. Preserve published IDs/links and use stable
descriptive references. No hand-reserved counters or shared index edits in PRs.
Implement only actual namespaces after specifying/testing their CI allocation;
no speculative registry service. See [CI identifiers](../specifications/ci-identifiers.md).
