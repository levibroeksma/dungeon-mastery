# Observed SDK lock graph through a metadata-only gateway

Status: bounded SDK lock/metadata proof observed; whole #25 remains draft in PR83. Source authorization: accepted
metadata-before-install dependency policy, #25 technical proof and the existing
provided-Cargo synthetic qualification. Base main d4b7fd6; implementation starts
at child head c67b91d. No new dependencies, infrastructure, deployments or cost.

## Scope and fixed inputs

Observe a freshly generated Cargo lock for the official workers-rs0.9.0 hello
world template dependency shape: worker and worker-macros, each exact=0.9.0,
edition2021, no extra feature flags. Only a disposable first-party source stub
and build-marker script exist. No application SDK manifest is activated.
This records Cargo's resolution and corroborates selected records; it does NOT
independently implement semver/feature/cfg resolution, qualify an SDK build,
admit package execution or grant installation permission.

Public interfaces: `parse_lock(body)` returns a sorted list of records with
package/version/checksum (root checksum None) and dependencies as a sorted list
of {package,version}. ROOT=`dm-worker-metadata-candidate`, version0.0.0; PINS=
worker0.9.0 and worker-macros0.9.0. Other records must be canonical crates.io,
unique exact versions/checksums, structurally reachable from root. Ambiguous,
missing, duplicate or foreign-source references and unexpected fields reject.

`MetadataGateway()` is a context manager exposing `origin`, `port`, `indexes`
and `check()`. GET /index/config.json returns a private artifact sink. Only
/index/<canonical sparse package path> can trigger bounded canonical index reads.
No arbitrary forward proxy, credential/body/query/fragment, foreign Host/URI,
CONNECT, artifacts or alternate source. Forbidden/excessive requests poison the
whole observation. Tests patch the module's `read_document` with synthetic index
bytes; they cannot serve artifact bodies. Real loopback tests never run Cargo.

`observe(cargo,rustc)` is the explicit native route. It first binds both physical
provided Linux tools to previously observed exact hashes, then reruns the closed
synthetic qualification. Fresh HOME/CARGO_HOME/config, clean subprocess env,
forced local proxy/source replacement, no inherited wrappers/credentials. Only
version probes (qualification) and fixed generate-lockfile; no metadata/build/
install/update/rustup command. Tool/source hashes and all no-artifact/no-target/
no-source-cache/no-marker invariants are checked around actual resolution.

After Cargo exits, inspect its complete lock structure and corroborate EVERY
registry record using that run's canonical index bytes plus fresh exact version
and dependencies API responses. Require checksum parity, non-yanked state and
real UTC age>=48h. Preserve all API feature/optional/target/build/dev declarations;
every observed lock edge must reference a declared package. No independent
active-feature/target-set or build-compatibility claim. Drift, unknown schemas,
young/missing metadata or unsupported graph blocks without fallback.

## Bounds and assertions

At most192 index/package identities,384 native HTTP requests,64MiB total index
bytes,128MiB served bytes,1MiB lock,192 registry records,64KiB native output,
8MiB emitted report; existing reader response/row/dependency limits still apply.
Observation/admission deadline240seconds, each canonical read15seconds, native
command bounded by remaining budget. Checks occur between reads; an in-flight
read and server cleanup can finish after that deadline, within the five-minute
CI step envelope. This is not a claim of a hard240-second whole-call timeout. Existing native capture is a post-exit size bound,
not a disk quota/process sandbox. Metadata gateway likewise is NOT OS network
containment for malicious provided tools. Reviewed provided bytes are required.
No reserved Cloud port is selected. Workspace/server clean up on either result.

| Condition | Expected observable result |
| --- | --- |
| Unknown/missing/mixed/changed tool bytes | Reject before qualification/native execution |
| Fixed metadata-only mode | Fresh private inputs, exact root pins, no artifacts/build/source outputs |
| Valid canonical lock | Exact identities, sources, checksums and unambiguous reachable edges retained |
| Artifact/foreign/unknown/excessive HTTP | Empty rejection, poisoned observation, no fallback |
| Any selected record not corroborated or age<48h | Whole observation blocked |
| Success | Source/tool/lock/manifest hashes, exact graph and corroborated records; explicit NOT-INSTALL result |

## Verification plan

Specification then failing Python public-boundary tests. Implement the smallest
fixed observer. Discovery tests never execute native Cargo. Only an explicit
provided-tool CI invocation can prove actual SDK lock generation; mocked success
is not native evidence. Review and stage sources, run fresh repository security
review before CI starts native observation. Keep missing-target guard and full
Worker criteria; this scope cannot turn an incomplete PR green by omission.

No install, target repair, private component materialization, WASM/runtime result,
API-choice acceptance or all-security-completeness claim is introduced.

## Boundary evidence before native observation

An isolated agent wrote the first public test and observed actual missing-module
Red before implementation. Its nine tests cover exact pins, multiple-version
reference ambiguity, foreign sources/checksums, duplicate/orphan records, real
loopback metadata/rejection/request-budget behavior and rejection of unknown
provided tool bytes before any socket/process. Root reviewed/copied the frozen
file and added a tenth test of mocked NEGATIVE native outcomes: changed inputs,
missing lock, unexpected project files, artifact/source cache and target output
must reject before candidate API reads. Such mocks are never native proof.

A content-type adjustment accidentally reparsed a malformed URI in the rejection
path; the existing malformed-URI case was Red, then Green after selecting the
reply media type only from an already validated path. No test was weakened.
Ten focused Python cases pass. Local Cargo is absent; actual provided-Cargo SDK
lock generation and selected-record corroboration remain unproved until CI.

Independent read-only review confirmed the command/env/pin envelope and exposed
header-presence/duplicate-length gaps; root also identified that alternate-source
fields in unselected index rows could reach Cargo before selected-record review.
Eleven new failing subcases reproduced those gaps. The gateway now validates
ALL served rows against known v1/v2 fields, bounded dependency objects and
registry absent/null only; git/path/artifact/alternate/unknown forms reject
before response. Credential/Transfer-Encoding headers reject by presence, even
empty, and Content-Length must be absent or one literal0. All ten focused cases
then passed. The separate candidate reader's broader canonical declaration
support is unchanged; this native observer deliberately supports less.

The native route emits a clearly labeled lock-only summary after actual
no-artifact/output checks, before API corroboration. A later metadata/age failure
still exits nonzero; that summary is never complete-candidate or install proof.
Only the final full report establishes this limited corroboration result.

## First actual native invocation and compatibility follow-up

[Run50626035245](https://github.com/levibroeksma/dungeon-mastery/actions/runs/50626035245),
job156214065002/head6ebd81f3d1d3a7857e5724f7d5ac6a1f69dd7bdd,
passed398 Python tests, fresh source review, closed Cargo qualification and the
actual native core, then blocked with `gateway request` before a valid lock-only
summary. The target check and later steps were skipped. No native SDK graph or
installation result was established. No raw native/provider output was exposed.

A rejected canonical index could be obscured by a later successful request
resetting the diagnostic. A new Red test preserved that sequence; the gateway
now retains its FIRST sanitized failure until cleanup. The conservative failure
result itself was always retained. The reader's explicit web-sys-only metadata
profile was extended from actual bounded metadata measurements; the total64MiB
index admission check uses each package's bound before retrieval. Unknown
sources/schemas still reject before reaching Cargo. Both new regressions pass;
actual fixed SDK observation must run again, without assuming the first generic
failure's precise cause or reusing an old qualification as approval.

## Actual lock observation after the scoped metadata correction

[Run50626970752](https://github.com/levibroeksma/dungeon-mastery/actions/runs/50626970752),
job156216969311/headca541ce44fbea59c7e13f10c38f128ff996e70d3, passed400
boundaries, security review, qualification and native core. The actual provided
Cargo generated a structurally checked lock with81 registry records,80 distinct
index packages,81 HTTP requests and9527100 index bytes; zero artifact requests,
no target/source-cache/build marker. Lock SHA-256:
`0d4baf1237274f7a08f282222ef8b44b8b7144612a703f7623452f9cf4980866`;
manifest SHA-256:
`972df40f6fa1423af9d97342742ab12dbc9c948a37ce1b24c6ba42b3e7e254dd`.
The emitted profile was explicitly lock-only, not complete corroboration.

API corroboration then failed at bytes1.12.2, whose official API omits an alias
present in the index. See the bounded reader's provenance correction. The whole
job failed and target/later stages were skipped; no complete SDK candidate or
installation was accepted. The native observation must pass again with all
selected metadata corroborated before a stronger result is claimed.

## Recent-version selection before re-observation

Run50643846271/job156269887794/head3da1d046259c5eadcb9bb1ffe8f9c9c96f162781
passed401 boundaries/security/qualification/native core and reproduced the same
81-record lock with zero artifacts. API corroboration reached smallvec1.16.7,
published2026-12-19T09:16:56.249534Z: it was genuinely under48h. Do not install
it, bypass its age check or disguise it as a source/schema failure.

New bounded selection mode: after validating ALL raw index rows/sources, omit
only rows whose canonical index pubtime is a valid explicit timestamp known
under48h at the real frozen selection time. This optional field is a conservative
selection HINT, not admission evidence. Missing/malformed/future hints do not
prove age and are not eligible for this pruning rule; any selected record still
must pass its precise exact-version API timestamp and all correlation checks.
Keep original canonical bytes/hashes for API corroboration, expose separately
served bytes/exclusion hints, and preserve each retained raw row unchanged.
Do not fabricate versions, change requirements or add a transitive direct pin.
Cargo remains the resolver for unchanged exact worker+worker-macros root pins.

Before the actual SDK run, a separate fixed synthetic native qualification must
prove that removing only the recent leaf1.1.0 record makes the same generate-
lockfile command choose old leaf1.0.0 within ^1.0, without any artifacts/builds.
The existing unfiltered qualification/CLI remains unchanged by default. Neither
synthetic case is a real package age/advisory approval. The observer accepts
only the explicit filtered-qualification profile before using this selection
mode. Its final report lists pruning hints separately; selected APIs must all
meet real48h, and explicit alias contradictions/ambiguity still reject.

Assertions before native proof:49h survives/1h prunes, exact48h survives,
missing/invalid/future hints do not grant age; an old-looking index hint cannot
make a young API pass; default qualification still expects leaf1.1.0 and the
new fixed qualifier expects1.0.0. No install/update/rustup command is added.

Selection boundary tests were initially Red with the new helper/qualification
interfaces absent. Thirty focused Cargo cases now pass: raw retained rows stay
byte-identical; source validation happens before pruning, even when an unsafe
row is recent; a ten-day-old hint cannot admit a one-hour-old API version.
The native observer requires the separate fixed filtered profile, leaf1.0.0
and exactly excluded leaf1.1.0 before processing the real SDK. The unfiltered
CLI/default still validates leaf1.1.0. No mocked positive native result is used.
Actual filtered qualification and all-selected SDK corroboration remain pending
until the next explicit CI run. Original index bytes are retained for source
hash/API checks; served bytes and pruning hints are separate observations.

An independent static review found no age/source bypass and identified that the
progress line could include all growing pruning hints before the final output
cap. A mocked NEGATIVE observer case was Red with10190577 emitted bytes. Progress
now exposes fixed counters/pruned-count only; both stdout records together are
checked against8MiB. The same blocked test emits under2KiB and never reads a
candidate API. Final detailed hints remain bounded with the full report. All30
focused Cargo cases pass; none of these mocked cases is native evidence.

## Filtered qualification diagnostic follow-up

Run50646398803/job156277871721/head1e75bbef48b8ae02a8952861ef036eb321894193
passed404 Python boundaries, security review, original unfiltered native
qualification and native core. The separate filtered qualification blocked
before SDK observation; no filtered native or complete SDK proof was obtained.
The generic stage hid its specific rejection. A new Red boundary assertion
requires fixed allowlisted diagnostic labels for known fixture failures;
unknown exception text remains hidden, with no raw native/provider output.
The operation still blocks; the next actual CI must establish the cause.

Run50647030247/job156279854184/heada43598b0c54ec59c433d2971f5998940cb7a4b8b
passed405 boundaries, security review, unfiltered qualification and native core;
the new fixed diagnostic identifies a native command exit inside the filtered
fixture, not a completed SDK or target observation. No raw output is exposed.
Fresh canonical index reads for worker and smallvec show UTC second timestamps
with literal Z (for example smallvec1.16.7:2026-12-19T09:16:56Z). The synthetic
filtered case alone had introduced fractional-second/+00:00 timestamp hints.
Align that case with the actually observed canonical form; keep all other raw
row fields, the strict filter, default unfiltered case and real API48h gate.
This is a protocol compatibility hypothesis until the next real native proof,
not evidence of Cargo's exact parsing error. A new initially Red pure assertion
binds the fixture's timestamp form and unchanged non-time fields. The bounded
lock-only progress record now also retains the successful filtered qualification
profile/leaf/exclusion/lock hash, so later API failures cannot hide that evidence.

## Actual filtered native qualification and all-selected corroboration

[Run50647611115](https://github.com/levibroeksma/dungeon-mastery/actions/runs/50647611115),
job156281658062/head5039b55b7e3efe034701ed8d201ab61cd2790c26,
passed406 Python boundaries, fresh repository security review, the original
unfiltered qualification and native core. The timestamp-aligned filtered case
also passed its actual native checks: leaf1.0.0, excluded1.1.0, synthetic lock
SHA-256 `fe8e5913e86baf3264c5bd257c936cd82d950d4c5e5cb1ec629ab0f467639746`.
This demonstrates compatibility of the canonical-form case; raw Cargo error
output from the earlier offset/fractional case was never disclosed or parsed.

The real SDK observation then completed2026-12-20T16:04:13.579169Z, started
16:03:45.740167Z, with profile
`observed-sdk-lock-and-metadata-not-install-approval`. Actual provided tool hashes
remain those recorded above. Exact unchanged root worker+worker-macros0.9.0:
81 registry records plus one first-party root;80 index packages,81 metadata HTTP
requests,9527100 original index bytes,9526081 served bytes, zero artifact requests,
no source cache/target/build marker. SDK lock SHA-256:
`55a30ab8a246f6b5b142093089b6f1961a06eefa040fd0f2713caa883227f975`;
manifest SHA-256 remains972df40f6fa1423af9d97342742ab12dbc9c948a37ce1b24c6ba42b3e7e254dd.

Exactly one recent index hint was pruned: smallvec1.16.7, canonical index pubtime
2026-12-19T09:16:56Z. Cargo selected smallvec1.16.6, whose precise API publication
is2026-11-18T08:09:40.352001Z. Every selected registry record passed the fresh
index/API identity, declarations, checksum, non-yanked and precise>=48h checks;
the newest selected API publication was autocfg1.5.2 on2026-12-14T01:49:50.167448Z.
Original index hashes and all exact API response hashes are retained in the
actual final JSON report. Aliases omitted by the API remain index-only facts.

This completes the limited metadata observation, not an independent feature/cfg
resolver, archive/advisory/source execution review or installation permit. The
next unchanged target step then blocked: WASM target directory unavailable;
no installation attempted. Later stages were skipped, and the WHOLE CI/PR is
still red. Identity50647611218 and IDregistry50647611120 passed. Actual SDK
adapter, WASM build, local Worker runtime and API-choice acceptance remain open.

### Separate source-bounded advisory snapshot

An explicit read-only batch reused the existing `fetch_advisories` implementation
against exactly the81 identities/checksums in the observed graph. Before lookup,
the lock text hash and `parse_lock` result were checked against the observed
report; the manifest hash matched the fixed candidate. Source report SHA-256:
`a136807704d1499c47d876d7c0247ec75afeb9a1cf4425d88edef7e669c42ca5`.
From2026-12-20T16:05:21.714312Z to16:07:31.852640Z,243 bounded exact-version
GitHub advisory queries (reviewed/unreviewed/malware) completed with zero active
findings. Each result retains its exact package/version, endpoints and check time.
Supplied project credentials were used without fallback; no package/native code
or artifact was fetched. This historical snapshot is separate from CI metadata
observation and is not a new executable installation gate, freshness permit,
Rust-toolchain advisory coverage or guarantee of absence of unknown flaws.
