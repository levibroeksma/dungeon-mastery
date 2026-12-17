# Dependency acceptance policy

Status: proposed implementation of approved M04-01 requirements; owner review
pending. Specification: [E01-M04-01](../specifications/e01-m04-01.md).
Threats and observed tooling: [bootstrap threat model](bootstrap-threat-model.md).
Follow the [coding standards](../contributing/coding-standards.md) and
[approved scope notes](../planning/approved-scope-notes.md).

## Boundary and minimalism

Before adding a dependency, explain why existing project code or a standard
library is insufficient, its smallest required responsibility and its effect
on the actual target. Do not select libraries for future-only abstractions.
This policy does not approve any package, toolchain or plugin installation.
The executable gate and its integration are the separate M04-02 task (#21).
When installing a locked graph, follow the [guarded installation procedure](locked-installation.md).
For the current repository/locked-graph preflight and finding dispositions, use
[security review](security-review.md). Its known-shape/advisory observations do
not replace the full gate or grant package/script execution approval.
Until its required pre-install evidence is demonstrated, package changes stay
blocked; a policy document or post-install scan is not that evidence.

The boundary is before artifact download, install, unpacking into an executable
path, or execution of package code. Metadata-only inspection of manifests,
lockfiles and authenticated source records may establish a candidate graph.
A resolver must be proved not to fetch package artifacts or run lifecycle,
plugin/build code before it is permitted as part of the gate. If that cannot
be demonstrated, stop the affected dependency change instead of installing
first. A package-manager dry-run/lockfile-only flag is not sufficient proof.

## Trusted origins and exact candidates

Default registry origins for the planned ecosystems are the canonical HTTPS
npm registry `registry.npmjs.org` and Rust `crates.io`/its official index/API and
linked `static.crates.io` distribution. Verify exact package spelling (including
scope), real version existence, registry/source identity and expected artifact
integrity/checksum. A familiar name, search result, reachable hostname or an
allowlisted network domain alone is not trust evidence. Review unexpected
publisher/repository/source changes and registry redirects instead of following
a new origin silently. Record the metadata endpoint and retrieval time.

There is no approved arbitrary mirror, git dependency, mutable branch/tag,
local vendor import or package URL bypass. Such a source needs its own reviewed
origin, immutable identity, reliable publication evidence and matching checks;
until supported, block it. Pin git-based executable tooling/Actions to reviewed
immutable revisions if later approved; a commit date alone does not establish a
trusted release/publication time. The bootstrap threat model covers non-registry
toolchain/plugin provenance; it is not automatically satisfied by npm/Cargo rules.

## Complete graph, age and locked reproduction

Resolve exact versions without installing or executing candidates. Evaluate the
whole selected graph, not just the requested package: direct and transitive
entries, build/dev dependencies, optional features, target/platform-specific
variants and binaries or package managers that a wrapper could fetch. Evidence
states which targets/features/install modes are covered. An unexamined optional
or target variant cannot later be enabled under the same approval.

For every selected new/changed version, require a trustworthy publication
timestamp and at least 48 elapsed hours before the actual installation boundary:
`check_time_utc - publication_time_utc >= 48 hours`. Use the real UTC clock;
parse explicit offsets to instants, reject missing/invalid/future timestamps,
and do not use a local file mtime, version string or guessed release date.
Exactly 47h59m fails and exactly 48h00m passes the age predicate. Passing age
alone does not establish safety, origin, graph completeness or vulnerability
acceptance. Every other check must pass as well; do not round dates to days.

Pin the resolved lockfile and package/source integrity for each supported mode.
The evidence packet binds manifest and lockfile hashes, exact resolved entries,
source, metadata/publication/check times, target/features, gate/tool version and
result. Before install, verify the inputs still match that packet; any manifest,
lockfile, source, feature, target, tool or integrity change invalidates reuse.
CI uses those same locked versions and checks before execution, never a floating
version range that silently resolves a different graph.

An unchanged previously validated lockfile should remain reproducible without
unnecessary re-resolution. Reuse its exact graph and matching validated evidence
only within its recorded scope; still verify integrity, applicable vulnerability
policy and required proof. A registry unavailable when proof is needed blocks;
a cache or prior green run is not an implicit stale-evidence fallback. M04-02
must specify/verify safe evidence reuse rather than promising offline acceptance.

## Fail-closed outcomes and executable code

| Condition before install | Required outcome |
| --- | --- |
| Unknown/nonexistent package or version, suspicious spelling/source | Block and report the exact candidate/source problem |
| Missing/unreliable publication timestamp, future time or uncertain clock | Block; do not infer age or replace it with a commit date |
| Any transitive/optional/build/dev/target version is too young | Block the affected graph, even if the top-level version is old |
| Registry unavailable, response malformed/rate-limited or graph incomplete | Block; preserve bounded diagnostics without secrets and retry read-only later |
| Lock/source/integrity or target/features differ from evidence | Invalidate evidence and check the new exact graph first |
| Safe metadata-only resolution cannot be demonstrated | Block; no install-first experiment |
| Old package is compromised or has an unresolved security finding | Age does not override the finding; review a safe alternative |

Review lifecycle/install scripts, Rust build scripts, procedural macros, native
addons, downloaded executables and tool/plugin hooks as code execution. Disabling
one class of lifecycle scripts does not make all other build/runtime code safe.
Minimize privileges and secrets exposed to installation/builds, separate checks
from credentialed deploy steps, and record needed exceptions to execution mode.
No automatic build step may fetch an additional unvalidated tool or dependency.
Known-vulnerability/suspicious-change checks supplement provenance and age;
M04's later tasks choose their tooling without installing it ahead of the gate.

## Review packet and proposed emergency procedure

Normal review supplies need/alternatives, exact source/version/complete graph,
lock and integrity evidence, real timestamp/clock calculation for every entry,
target/features and scripts/execution permissions, applicable findings, planned
commands and the successful pre-install result. Redacted evidence is short and
reviewable; tokens, private registry credentials and production data are absent.
Missing required fields or an unverifiable result means no approval to install.

**Proposed only — no automatic bypass:** an urgent security patch below the
48-hour threshold requires a separately specified exception and explicit owner
approval before installation. State the affected exact versions/transitives,
credible urgency/advisory, alternatives including deferral, risk and compensating
controls, permitted environment/command, reviewer/owner, expiry and rollback/
removal condition. Retain the approval and check evidence; no blanket exception,
self-approval by an agent, "urgent" label or environment flag grants it. Origin,
existence, integrity and the rest of the graph are still checked. This proposal
is not an exception approved for any current package and adds no bypass flag.
