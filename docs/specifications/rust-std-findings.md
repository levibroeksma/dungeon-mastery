# Fixed standard-library finding and source-readiness checks

Internal #25 / draft #83, base fccc531. This implements the six manual std
classifications as per-finding data and checks freshness of their official
source identities. It does not install, acquire component artifacts, invoke a
compiler or grant materialization/build permission.

## Interfaces and supported scope

`classify(version, channel, target, macos_version=None)` returns exactly six
fixed IDs with addressed/not-applicable/blocked-or-unresolved statuses. Stable
version triples and known Linux/Windows/WASM/REDOX/macOS targets are supported
as data only. Nightly/beta remain unresolved; malformed inputs reject. VecDeque
retains its explicit1.3–1.22 affected range; pre1.29.1 repeat is conservatively
blocked without inventing an introduction release; stable1.34.0/1.34.1 type_id
blocks; pre1.58.1 remove_dir_all blocks and residual REDOX/old-or-unknown macOS
remains unresolved; the two Windows fixes retain separate thresholds.

`validate_sources(blog, rustsec)` checks strict JSON payloads: complete recursive
blog tree, unique bounded canonical paths, reviewed content-tree identity and
all nine reviewed std primary/release blob identities; the historical RustSec
record must retain its exact path/type/SHA. This checks authenticated provider
metadata identities, not newly downloaded source bodies or semantic completeness.
An unchanged source tree cannot complete other unreviewed findings.

`read_document(url)` permits only two fixed canonical GitHub API endpoints,
with explicit JSON media/identity encoding, one bounded response, no redirects,
pagination, duplicate headers or unknown URLs. Existing GH_TOKEN is used only
for those API requests; supplied authentication failure never retries anonymously.
Limits:2MiB/document,15-second socket timeout,4096 tree entries,1024 path bytes.
These are not an aggregate wall-clock deadline or a process/network sandbox.

The no-argument `review()`/CLI always selects official stable1.100.1 and
wasm32-unknown-unknown, observes real UTC and fresh source identities, and returns
an explicitly NOT-INSTALL result. No caller clock, candidate, saved report,
artifact endpoint or approval override exists. Later full pre-install/execution
logic must perform its remaining component/tool/age/bytes/role checks afresh.

## Verification assertions

Specify, then actual public-boundary Red, then minimal implementation. Positive
fixtures are data checks only. Cover known affected versions independently of
age/hash, REDOX/macOS/channel conditions and incomplete Windows fixes; unknown
inputs; changed/missing/duplicate/truncated sources; malformed/paginated/encoded
transport; disallowed URLs before open and one-shot failure without auth fallback.
Discovery never performs a provider/native/artifact operation. Actual source
compatibility is pending coordinator review and explicit CI.


Initial actual Red was public test import failure with the module absent. After
implementation, seven focused cases pass, including affected-version matrix,
residual/platform/channel distinctions, source identity/schema failures and
one-shot credentialed transport failure without raw error text. These are pure
fixtures/mocked transport results; no live source, native command or artifact
was accessed by discovery. Coordinator live CI evidence remains pending.


The final report retains each fixed source endpoint and SHA-256 of its actual
response bytes alongside the UTC check interval. A new DATA-fixture assertion
was Red with the response bindings absent, then Green after adding them. A
backwards-clock fixture with both valid source documents still withholds a
report. These mocked responses are explicitly not live source evidence. Any
future full component gate must also compare the fixed version/channel/target
bindings with its own exact candidate and perform all remaining checks; this
module alone is never admission or a saved-report installation permit.


Fixed internal review stages identify finding conditions, blog read, RustSec
read, source identities and clock failures without forwarding any response or
exception text. New diagnostic assertions were actually Red for a synthetic
private source error and a backwards-clock failure; only fixed labels now
escape the review wrapper. Pure public parser errors retain their fixed text.

## Actual source observation

[CI50722679452](https://github.com/levibroeksma/dungeon-mastery/actions/runs/50722679452),
job156518321852, head4e5febc688d0be95c5820f56a77c0753f4d84042,
passed427 Python tests and fresh repository security review before running this
profile against the live canonical sources. The actual UTC interval was
2026-12-21T03:40:37.328203Z–03:40:38.014673Z. All six fixed findings had their
expected scoped dispositions: four addressed and the two Windows findings
not applicable to the fixed stable1.100.1 WASM target.

The complete1540-entry blog tree retained reviewed content tree
`e4f472bdf8bdc5c038ed53dc94f654b3a81d445e` and all nine source blob identities;
the historical RustSec record retained `87c118e5fa34e3619983f20cd95ec4d856782ff3`.
Actual response SHA-256 bindings were:

| Fixed source | Response SHA-256 |
| --- | --- |
| Official Rust blog recursive tree | `dd951721b713389467fa69ec6925a794b3f3d6bd10b8ac0b0cc963316aa11a98` |
| Historical RustSec std record | `7e73dc8fe8fce519b30ae5e67c6c13bbc2fddec7f6d24a11a84487a4deeeab82` |

Original Cargo qualification, native core, provided-tool observation, SDK and
workspace metadata profiles also passed. The unchanged Worker-target guard then
failed at03:41:20Z because the WASM target was absent; later steps were skipped.
Identity50722679445 and IDregistry50722679439 passed. Whole CI remains red and
PR83 draft. This live read is historical evidence only, never a reusable permit
for component acquisition, materialization, compilation or Worker execution.
