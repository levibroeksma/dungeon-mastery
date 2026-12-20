# Cargo sparse-index and API candidate metadata

Status: specified internal #25 implementation in draft PR #83.
Source authorization: the accepted dependency policy requires metadata-only
graph preparation before SDK acquisition. Parent #82 was human-merged into main
as `d4b7fd65fdced9e807e7cd1741d60c5337e477e0`; actual #83 retargeted to main
and incorporated that revision as signed merge `af2a45423b9345ce988d97c8a1981e92107743e9`.

## Goal and scope

Read one exact Cargo candidate from the canonical sparse index and corroborate
its identity/checksum, publication age, features and dependency declarations
against the exact crates.io version and dependencies endpoints. Preserve range,
optional, build/dev, target and feature declarations as data. Aliases are index-
declared unless the API explicitly supplies them; provenance is retained. Do not evaluate
Cargo resolution or claim a complete selected graph, supported build profile,
advisory clearance, artifact review or installation permission.

The current shared exact-only gate remains unchanged. This separate reader
prepares inputs for later proven metadata-only resolution. It never downloads
crate archives, invokes Cargo, writes a lock, extracts or executes packages.
The existing closed Cargo fixture proves only its own synthetic operation.

## Acceptance criteria

| Condition | Observable result | Verification |
| --- | --- | --- |
| Invalid name/version or endpoint substitution | Reject before network access | Boundary tests |
| Canonical index response | Bounded strict NDJSON, unique version identities; select exact record | Parser tests |
| Redirect, encoding, duplicate headers, Link, wrong media/status/URL/length, oversized response | Reject with fixed diagnostics | Transport doubles |
| Index/API name, version, checksum, yank, features or dependencies differ | Reject; no partial candidate evidence | Changed-field tests |
| Features v2, ranges, optional/build/dev/target and aliases | Preserve and correlate declarations; no resolver/target-evaluation claim | Positive synthetic fixtures |
| Too young/future/missing publication or backward clock | Reject using shared real-UTC ≥48h predicate | Boundary tests and live reader |
| Successful explicit lookup | Emit source/hash/time and normalized metadata only; no command/artifact/install API | Source review and actual SDK read |

## Implementation and verification plan

Write failing public-interface tests before the standard-library reader. Fixed
canonical HTTPS endpoints only, no arbitrary URLs, inherited auth headers or
redirects. Native proxy/CA behavior follows the existing registry client; it is
not an OS network sandbox. Index limit4MiB (web-sys only8MiB),4096 versions and128KiB per line;
API responses2MiB; at most256 declarations,512 feature names (web-sys only4096) and512 values per feature. No pagination
or unknown dependency/selected-index schema is silently accepted.

The exact version API provides the explicit publication instant and checksum;
its positive version ID binds every dependency row. Index `features` and
`features2` merge only without duplicate names. The API must provide the same
sets. Declaration order is irrelevant; duplicates are rejected. `registry` may
only be absent/null or the canonical crates.io git-index URL. Unsupported
artifact/binary dependency forms and unknown fields fail closed. Inert minimum
Rust/version/link metadata is reported, without compiler/ABI qualification.

CLI: `python3 tooling/cargo_sparse_metadata.py worker 0.9.0`. Test discovery uses
only synthetic documents and transport doubles; no network or native execution.
Actual live candidate lookup is explicit and uses the real clock. No fixture
clock or cached report is an installation permit.

Dependencies, migrations, resources, cost and flags: none. Python standard library
and existing pure JSON/metadata predicates only. PR remains draft; human review
and all actual SDK/Worker criteria remain open.

## Evidence and review

Pre-implementation read-only observation: worker0.9.0 is version ID3791764,
published2026-11-11T23:44:05.241001Z. Its193736-byte index contained59 versions;
selected schema v2 splits axum/timezone features into `features2`. API reports28
dependency rows. This establishes schema facts only, not reader success or a graph.
Red/Green and actual reader evidence follow after implementation.

Actual Red: focused discovery failed with `ModuleNotFoundError` before the
reader existed. All eight focused cases now pass, including16 distinct
correlation drifts and the shared48h/47h59 predicates with synthetic clocks. No mocked read counts
as real source evidence. Explicit live reader succeeded at
2026-12-20T11:25:25.934290Z for worker0.9.0: version ID3791764,28 declarations,
six feature names, index SHA-256
`4ad82f7e2c75cadf6c80146eabc9a8173800461dc677b897fb79dc3fe815f2cc`,
checksum `1d055db1ea6baa6c329730897f63ff7b6ac93c46a9f053804e497e5960eb98e3`.
Publication is2026-11-11T23:44:05.241001Z. Exactly three canonical metadata
endpoints were read; no artifact or native process interface exists in the reader.
This is one candidate, not a resolved SDK graph or feature/target selection.

Independent read-only source review reran the original seven cases and found
no blocker for the single-candidate role. It identified Python MIME parsing
accepting an absent Content-Type as text/plain. A new missing-header case was
Red before requiring exactly one explicit Content-Type; all eight cases then
passed, including valid canonical responses and archive/foreign-source rejection
before opening a connection. Minimum Rust/links remain index-declared data,
without an API-correlated compiler qualification claim.

The stricter explicit-header reader passed a fresh real lookup again at
2026-12-20T11:29:20.263292+00:00, still28 declarations/six features and the same
selected version/checksum. This remains metadata-only evidence.

## Scoped web-sys metadata compatibility

The actual official web-sys index is4541522bytes,107versions, largest line54474
bytes, maximum1727 feature names and seven values per feature (schema1). Its
observed SHA-256 is`b517888bb837f19248bd85ca0f821b776409a5a254041943b337852b26475b95`.
These generated interface metadata exceed the original4MiB/512-name bounds.
Only this canonical package receives an8MiB index/4096-feature-name profile;
other packages,128KiB lines,512 values/feature and2MiB API responses keep their
existing bounds. A new test was Red for the larger named profile before the
change, then Green; it also proves worker retains the smaller default bounds.

An explicit fresh real lookup of web-sys0.3.107 passed at
2026-12-20T12:42:45.593459Z:1727 features,3 dependency declarations, publication
2026-10-30T06:15:08.844914Z and checksum
`d7d179596ff5ec0f6de4db64d54011bde6289cc49603d3a6e4ce3f329207ab88`.
This was metadata compatibility research, not a selected-lock/build approval.

## API alias omission observed in bytes

The actual SDK observer selected bytes1.12.2. Its index names the optional
portable-atomic dependency by alias `extra-platforms`, but the exact API response
contains only crate_id=portable-atomic and no explicit_name_in_toml. Treating a
missing field as the default package name was an incorrect assumption, not a
source mismatch. No package was acquired or installed by that failed read.

A new positive was Red before the correction. Common package/requirement/kind/
optional/default-feature/features/target fields now match through a unique
one-to-one correspondence. Index aliases remain unchanged. Every declaration
reports alias_api_confirmed=false when the API omits its alias; an explicit API
alias must agree and is marked true. Missing/extra declarations, duplicate IDs,
ambiguous matches and explicit conflicting aliases still reject. The former
negative assertion for an omitted alias now tests an explicitly conflicting
alias, preserving the actual required rejection while covering the real schema.

All ten focused reader cases pass. The real bytes1.12.2 lookup passed again at
2026-12-20T15:22:38.829222Z with checksum
`776dfebd015e2d8732c684a2c71003674ccb49457b539b9e82151ba38e96dd7c`;
its four dependency aliases are truthfully labeled index-only. This remains
metadata correlation, not an SDK build/install or advisory result.

## Recent-index selection hints

`filter_recent_index` is a separate pure selection helper. Only the shared
predicate's known-under48h outcome omits a raw row; unknown/future/invalid hints
never count as age evidence. Retained raw row bytes are unchanged. The actual
selected API's precise timestamp still must pass48h, even if its index hint
looks old. This helper has no install or native command entry point. The SDK
observer alone uses it after every raw source/schema has been checked, and only
after a fixed filtered native qualification. See the candidate-graph specification.
