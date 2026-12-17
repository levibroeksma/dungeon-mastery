# Verify peer requirements in a supplied npm lock graph

Status: local graph slice accepted through owner-merged PR #76
(`f51e659da74c3aad9e033e438ef59e02a2df7e93`). Partial
[#15](https://github.com/levibroeksma/dungeon-mastery/issues/15).
Base: owner-merged #75, main790fcf7701b63b87c14cd209e5b1243d2ab93ae6.

## Need and scope

The supported Vue checking route needs official Vue types and vue-tsc. Canonical
metadata for vue-tsc declares a TypeScript peer `>=5.0.0`; Vue 3.5.47 declares an
optional TypeScript peer `*`. The current gate rejects all peer declarations.
Compiler-sfc parsing/transformation alone cannot establish strict template,
component-prop or event typing. Do not build a handwritten Vue type checker.

This change validates supplied local peer declarations and already locked
providers only. It does not resolve a version, query a registry, fetch artifacts,
install packages or execute code. It introduces no package change. Registry and
archive peer correlation plus actual offline installation are separate required
integration work; until then the full materializer and security reader still
reject peers. A local graph result grants no admission or execution permission.

For the subsequent explicit end-to-end profile, read the
[peer integration specification](npm-peer-installation.md). Statements below
about the full gate rejecting peers describe this parent slice's boundary;
the local graph API itself still supplies no install permission. Defaults remain
closed after that follow-up; only its fully verified explicit mode can proceed.

## Bounded profile

Keep default exact-only and the existing runtime-caret profile unchanged. A new
`runtime_peers=True` opt-in on the local npm graph requires explicit
`runtime_caret=True`; root normal/dev pins remain exact and root peers remain
unsupported. Installed peers accept exact stable versions, existing full stable
carets, the literal `*`, one `>=M.m.p` lower bound or one `<M` major upper bound. Selected provider versions
must be canonical full stable versions within the existing numeric/text bounds.
Unsupported combinations, whitespace, partials, prerelease/build, OR/AND, tilde,
URLs, aliases, git/workspaces and unknown metadata reject. Optional dependency
installation, bundle/workspace/override and Cargo restrictions remain intact.

Retain raw peer requirement text and the normalized optional boolean separately
from runtime declarations. `peerDependenciesMeta` can contain only declared peer
names, each with exactly one boolean `optional` key. Missing metadata means a
required peer. Empty peer/meta maps are permitted only in the explicit profile.

A provider must be found in the dependent's parent/ancestor node_modules scope;
the dependent's own node_modules cannot provide its peer. If that local
provider exists, reject rather than skipping it to use an ancestor. The nearest available
provider must satisfy the requirement; do not skip a wrong nearer version.
A missing optional provider is permitted and recorded without an edge. A present
optional provider must satisfy the same checks as a required provider. A missing
required provider rejects. Peer edges participate in graph reachability but stay
identifiable separately; unrelated locked entries still reject as orphans.

## Observable acceptance

| Condition | Result |
| --- | --- |
| Default/caret-only profile, root peers or invalid flag combination/type | Reject locally; existing full gate still rejects before metadata/artifact/native calls |
| Exact/caret/wildcard/lower-bound requirement and supplied stable provider | Match only the bounded documented syntax; select no replacement |
| Missing required peer or wrong nearest provider | Reject; do not search past mismatch |
| Absent optional peer | Preserve declaration, no provider/edge invented |
| Present optional peer with mismatch | Reject |
| Nested/scoped packages | Resolve from containing scope; own nested package cannot satisfy peer |
| Duplicate package locations with different valid peer providers | Preserve each location's declaration, provider and peer edge |
| Malformed peer metadata or otherwise unsupported graph | Reject without silently dropping declarations |
| Added unreachable entry | Reject even when peer profile is enabled |

## Verification and limits

Use Red–Green–Refactor on the public local graph API and pure requirement
comparison. Include scoped/nested/shadowed providers, missing/invalid optionals,
raw declaration preservation and unchanged defaults. Run existing full gate
negative regressions and explicitly assert that a graph accepted locally still
cannot enter the unextended registry/archive/install path. No external package
or native execution is needed for this slice.

Record fresh motivating metadata and immutable upstream npm peer/comparator
semantics before implementation. Candidate age/compatibility observations do
not approve a complete Vue dependencygraph. Complete #15 remains open, including
actual local/CI SFC checking, formatting/lint/tests and remaining project criteria.
No infrastructure, cost, data/migration, deployment, new ID or owner exception.


## Primary observations and semantics

Fresh canonical metadata inspection at 2026-12-17T13:04:45–46 UTC found an aged
investigation candidate: `vue-tsc@3.4.1` (published 2026-12-07T00:49:08.171Z),
`vue@3.5.47` (2026-12-03T07:11:49.610Z) and existing `typescript@6.0.3`
(2026-04-16T23:38:27.905Z). Canonical sources:
<https://registry.npmjs.org/vue-tsc>, <https://registry.npmjs.org/vue>,
<https://registry.npmjs.org/typescript>. Observed peers: vue-tsc requires
`>=5.0.0`; Vue optionally constrains `*`; Volar TypeScript/language-service
2.4.33 optionally constrain `<7`. This motivates precisely the peer-only
extensions. No complete closure/advisory/source/archive approval is claimed.
The newer vue-tsc3.4.2 and required language-core3.4.2 were still below48h;
there is no reason to bypass the age gate for this investigation.

Volar's [immutable TypeScript package manifest](https://github.com/volarjs/volar.js/blob/925c2143e05f9da108907c2a67ff245235210a62/packages/typescript/package.json)
explicitly tests an alias to plain TypeScript6.0.3, and its
[test matrix source](https://github.com/volarjs/volar.js/blob/925c2143e05f9da108907c2a67ff245235210a62/packages/typescript/tests/runTscExtensions.spec.ts#L60)
runs those aliases. This is stronger corroboration than intersecting version
ranges; it is still not our real combined Vue fixture or observed upstream CI.

Use the immutable npm/cli revision `3acf9a784798094a5feb43c2e1898429dd667cb6`:

- [Peer placement](https://github.com/npm/cli/blob/3acf9a784798094a5feb43c2e1898429dd667cb6/workspaces/arborist/lib/can-place-dep.js#L147)
  forbids installation inside the dependent except top nodes. This profile
  deliberately excludes root peers rather than implementing that exception.
- [Edge errors](https://github.com/npm/cli/blob/3acf9a784798094a5feb43c2e1898429dd667cb6/workspaces/arborist/lib/edge.js#L269)
  distinguish missing optional, missing required, PEER LOCAL and INVALID.
- [Nearest resolution](https://github.com/npm/cli/blob/3acf9a784798094a5feb43c2e1898429dd667cb6/workspaces/arborist/lib/node.js#L1571)
  checks children before the ancestor. A wrong provider cannot be skipped.
- [Optional peer documentation](https://github.com/npm/cli/blob/3acf9a784798094a5feb43c2e1898429dd667cb6/docs/lib/content/configuring-npm/package-json.md#L781)
  says absent optional peers are not automatically installed.

[The pinned node-semver range contract](https://github.com/npm/node-semver/blob/a25789b09b1192fa8414c35f2cd679ae2e1d5192/README.md#ranges)
defines comparator direction, `*` and partial-major upper bounds. For the
supported stable-only candidates `<7` means below7.0.0. The runtime matcher
continues to reject these new peer forms; no generic SemVer engine is added.


## Local verification and remaining integration

The new suite initially failed because the proposed peer comparator/API did not
exist. All14 peer tests now pass, covering the table above plus shared-provider
constraint intersections and the unchanged security/install boundaries. The full
existing tooling suite passes246 tests. Bootstrap passes with the same four
literal-bound TypeScript/Vue inputs; no package or lock bytes changed.

An independent read-only review found no correctness blocker and identified
coverage gaps. Added scoped provider names, successful ancestor fallback, deeper
invalid shadows, empty maps and the high-level security rejection case. The
install test explicitly asserts zero registry/artifact/native calls even for a
locally accepted peer graph. No native peer-install or real SFC-check result is
claimed. Existing native routines run unchanged in CI; current run links and
final review are recorded in the PR. Owner acceptance remains pending.

Next required scope: correlate each peer's raw requirement/optional marker at
lock, fresh registry and verified archive boundaries, record the selected mode,
and prove real disposable offline npm behavior before admitting a real graph.
Then validate every exact direct/transitive candidate and the actual Vue/SFC
checks. Do not copy upstream test aliases/bridge tooling into the project or
use their source matrix as a substitute for our fixtures.
