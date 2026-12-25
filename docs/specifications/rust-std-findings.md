# Fixed standard-library finding and source-readiness checks

## Reviewed source refresh — 2026-12-25

Actual CI51075035665/job157705140618 stopped at source identities on December22.
A fresh coordinator invocation reproduced that rejection before this update.
An independent read-only reviewer compared complete old/current content trees
and read every added/changed Markdown; the coordinator also read both new posts.
The literal binding advances from
`e4f472bdf8bdc5c038ed53dc94f654b3a81d445e` to
`e46d7dd3a5c08b6da2415cea52cc58fef69b1b10`, observed at official blog commit
`6e934174a3c3609d740f6322d60edc3f7db57d64` on2026-12-25T23:23:40Z.
The root recursive tree is nontruncated with1542 entries; recursive content
entries changed1363→1365 (1289→1291 blobs), with no deletion. All nine fixed std
blob identities and RustSec record87c118e5fa34e3619983f20cd95ec4d856782ff3
remain unchanged. Future drift still rejects; no automatic pin refresh exists.

Two added posts under `content/` were read completely:

| Path | Blob SHA | Disposition |
| --- | --- | --- |
| Rust-1.101.0.md | 502c56f4db6ab450d0f25a83f519f8e9afc97f73 | New release features/APIs; no new std disclosure/fix condition asserted. Does not qualify or upgrade the fixed1.100.1 candidate. |
| inside-rust/program-management-2026-fall.md | 94db5ee2b6a9092b7175b205f4fb99b034148121 | Governance/goals/funding roundup; security links refer to already inventoried targeted-account and Miri-cache warnings, not a new std flaw claim. |

Seven modified Markdown files only rename frontmatter team `the Program team`
to `the Program Management team`; all other text is unchanged:
`inside-rust/all-hands-2026-retrospective/index.md`,
`inside-rust/program-management-2026-jul-aug.md` and
`inside-rust/program-management-update-2026-{02,03,04,05,06}.md`.
Their two changed ancestor trees are `inside-rust` and its
`all-hands-2026-retrospective` child. This bounded changed-content review leaves
the six existing classifications unchanged. The historical lexical ledger is
still a historical inventory; neither it nor this refresh proves absence of
other flaws or grants installation/execution permission. The separate expired
Vue disposition continues to block repository security review.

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
