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
