# Correlate and materialize an explicitly reviewed npm peer graph

Status: implemented with synthetic local proof; owner review pending. Partial #15.
Parent: PR #76, head `eef2626c516ceffc5bca072e7030130f53bcefcd`, branch
`feat/e01-npm-peer-graph`. Root base: main790fcf7701b63b87c14cd209e5b1243d2ab93ae6.
The parent CI was green when this child began. The owner then merged #76 as
`f51e659da74c3aad9e033e438ef59e02a2df7e93`; publication uses refreshed main
after verifying that merge. No child PR existed yet, so automatic retargeting
was not exercised in this transition. Final freshness/CI remain required. Owner's latest instruction:
continue after green CI and target each child at its immediate predecessor.

## Goal and scope

Extend the [bounded local peer graph](npm-peer-graph.md) through fresh registry
correlation, verified archives, script-free offline npm and security preflight.
Retain the existing exact/caret-only modes. No real Vue/vue-tsc dependency change
or compiler execution is part of this slice. Metadata-only local admission is
insufficient until all new boundaries have concrete proof.

An explicit npm-only peer option requires the caret option. Both default off.
Record `stable-runtime-caret-peers-v1` in materialization/security evidence.
Roots stay exact, root peers stay forbidden, and unsupported fields/sources/
optional installation/workspace/bundle/platform modes continue to reject.

## Observable criteria

| Condition | Required result |
| --- | --- |
| Peers without explicit peer+caret mode; wrong flag types or flags on Cargo install/fetch | Reject before transport/artifact/native execution |
| Supplied valid peer graph | Match each parent location's raw requirement and optional boolean to the same fresh canonical registry response as its identity/source/age/SRI |
| Registry changes requirement or optional marker, even if selected version still fits | Reject before downloading any artifact |
| Correct-SRI archive changes peer requirement/optional marker | Reject before cache/native execution |
| Missing/young provider evidence, input drift or changed artifact bytes | Block without fallback or native execution |
| Missing required, invalid present optional, wrong nearest or own-child provider | Reject locally before registry calls |
| Absent optional peer | Preserve declaration; fetch/install no invented provider |
| Repeated required-present, optional-present and optional-absent synthetic scopes | Same original manifest/lock and verified payload; hooks/bin links remain disabled; no package code runs |
| Security preflight with explicit mode | Same selected graph/profile, complete active advisory/hook review; no saved report grants admission |

Raw peer tuples stay separate from ordinary runtime requirements throughout.
Different declarations are not equivalent merely because they both match the
selected version. Registry and archive proof covers every selected entry and
location, including two locations sharing package/version but different valid
providers. Preserve all old byte, source, age ≥48h, complete graph, strict JSON,
archive-path/size, frozen-lock and native-result checks.

## Verification and delivery

Use public install/security boundaries and Red–Green–Refactor. Synthetic tarballs
and exact metadata can prove negative boundaries without acquiring real packages.
Use already provided physical npm only after the production gate validates each
handwritten disposable fixture; test scripts remain disabled. Local and CI run
the same explicit native fixture routine. Discovery runs boundary tests only.
Record actual commands, results, review and immutable CI in the PR.

No new package/tool installation, paid resource, infrastructure, deployment,
data/migration, security exception or local ID. After owner acceptance, a real
Vue graph still needs its complete exact source/age/advisory/integrity packet
and separately reviewed strict SFC checking/execution. No full #15 acceptance.


Optional peers constrain providers but do not cause npm to install them. The
optional-present fixture selects its provider through a normal root as well,
matching the TypeScript use case. With npm11.19.1 an optional-only locked provider
was omitted during initial qualification; unchanged complete native byte checks
rejected that result. No production check was relaxed. Every selected locked
entry still has to materialize with exactly its verified bytes.

The repository security reader applies the npm profile only to npm pairs in a
mixed npm/Cargo repository; Cargo inspection stays unchanged. Cargo install and
fetch entry points reject npm-only options before lookup.


## Local evidence and review

Red: the initial public-boundary suite reported 25 missing peer-profile API
errors across seven tests. Green: all 256 tooling tests pass, including ten new
peer-install/security boundaries. Six actual CLI installations pass with
required-present, optional-present and optional-absent fixtures repeated.
The CLI parses both flags and literal synthetic input hashes; each call uses the
production metadata/archive/offline native path. npm11.19.1, Linux. Inputs and
selected verified payloads stay unchanged; hook sentinels never appear.
Gate SHA256: `6f550308992558cb91617edbfbb35c236c945f2abfe24bfbbfcc3787bfb57adb`.

Independent read-only review found no blocking production issue. It verified
178 dependency and 12 security tests, including the ten new boundaries. The
positive duplicate-provider case is proven by the parent local graph tests;
this slice adds a per-location registry mismatch negative. Positive duplicate
locations were not additionally materialized natively. This is a disclosed
coverage limit, not a claim that one registry record can ignore other locations.
Native CLI dispatch and CI use the same test routine. Actual current-head CI and
owner review/merge remain pending; the PR records their immutable evidence.
