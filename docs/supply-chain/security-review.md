# Review repository security before execution

Use this bounded #23 check with the existing
[dependency policy](dependency-policy.md) and [full install gate](locked-installation.md).
Age ≥48 hours does not establish safety. Owner approval and the original workflow
remain authoritative; this procedure does not authorize an install or exception.

## Run the review

After the identity gate, review and stage intended tracked changes. The scanner
rejects a Git index/working-tree mismatch; it does not reset or stage work for
you. This prevents a staged secret or lock change hiding behind an unstaged edit.
Nonignored untracked candidates are also scanned. Run:

```sh
python3 tooling/security_review.py --project . --npm-runtime-caret --npm-runtime-peers
```

The command needs existing Python and Git. It reads candidate bytes and metadata.
For the exact approved Vue graph below, it also qualifies provided physical npm
with generated first-party fixtures. It acquires no external package artifacts
and executes no candidate code, hooks or scanner package.
An unchanged candidate inventory and supported exact npm/Cargo lock graph are
required. It queries GitHub's reviewed, unreviewed and malware advisories for
every distinct selected exact package/version, including root-dev and transitive
entries. Fresh canonical npm metadata also discloses potential lifecycle hooks,
provided bins and gyp capability. Script values are never printed or executed.

The TS CLI and explicit TS fixture batch call the same preflight before loading
packages. The lower-level check_typescript helper is for reviewed callers; it
is not an alternative to this preflight. Existing literal compiler bindings and
fresh age/source/graph/archive/byte checks remain mandatory for each compiler
check. Generic dependency-only materialization is not execution approval; run
this review and the full gate before any newly approved use. No saved JSON
report/cache grants permission.

CI runs this review before its package/native checks on PRs and once weekly
(Monday 08:00 UTC), plus manual dispatch. The same normal command supplies a short
JSON report in existing job logs: inventory hash, source/check times, fixed IDs
and outcome. A failed stage stops subsequent execution. A scheduled finding
makes the existing run fail; no separate messaging/dashboard service is added.
GitHub scheduling/delivery is best-effort, not a response-time guarantee.

For GitHub merge enforcement, the owner adds the implemented green **Dependency
metadata tests** check from GitHub Actions to **protected-branches**, retaining
Project identity and strict up-to-date checks. Follow
[ADR 0001 owner configuration](../adr/0001-persistent-pr-bases.md#owner-configuration).
A failing workflow stops execution but is not a platform merge block until its
check is required. The agent does not acquire administration rights or claim
this setting from green CI alone; verify the saved effective rules.

## Disposition and exceptions

| Finding | Required action |
| --- | --- |
| Any matched credential/private-key shape | Block publication/execution; establish whether it is live without printing it. If live, revoke/rotate through the provider, remove it and assess prior publication/history. Re-run the check. Deleting a file does not revoke a credential. |
| Malware, critical or high advisory | Block; prioritize investigation/update/removal. Do not fetch or execute the affected package to investigate it. |
| Medium, low or unknown advisory | Block pending disposition; check affected version, actual target/use/reachability, available fix and credible exploit information. No exploit proof or older publication is not a waiver. |
| Withdrawn advisory | Validate withdrawal evidence and omit it from active findings; a clean source observation is not proof of package safety. |
| Install/prepare/root lifecycle hook or native gyp capability | Block pending explicit source and execution-mode review. The disclosed union covers preinstall/install/postinstall/prepublish/preprepare/prepare/postprepare; it does not assert every hook runs in every mode. Bin presence is disclosed, never linked or invoked by this check. |
| Unavailable, unauthorized, malformed, redirected, oversized or paginated source | Block; retry the same supported source later. Never substitute stale evidence, another account/source, or an anonymous retry after supplied credentials fail. |

Record the exact finding/package/version/source, affected scope, evidence,
severity and disposition in the existing finding/PR procedure. Do not label a
finding unreachable without examining the actual target and execution path.
A suspected false positive remains blocked until its cause is understood.

An exception follows the existing owner-approved security-exception procedure:
state the invariant, exact scope/version, reason, alternatives, compensating
controls, negative tests, owner, expiry and removal condition in a linked
specification/PR **before implementation**. The only implemented disposition is the exact [owner-approved Vue decision](reviews/vue-typecheck/README.md),
bound to `tooling/vue-typecheck`, its literal manifest/lock and every selected
context, source/SRI and decoded-command hash. It expires at
2026-12-24T13:33:20Z. Missing/changed bindings, another graph, unknown hooks/gyp
or any other finding block. Original findings and explicit dispositions remain
in the report. It adds no arbitrary allow-hook or disable-scan flag. Approval of a documented
exception still needs a separately reviewed implementation; it is not permission
to disable scans, weaken strictness, waive age/bytes, or self-merge.

## Coverage and limits

Known shapes: GitHub classic/fine-grained tokens, AWS access identifiers and
private-key headers. Tests assemble inert synthetic strings. Reports retain
rule/path/line only; a secret-shaped filename is replaced with its hash. Never
copy a real token into a fixture, issue or log. These patterns do not prove the
absence of every secret, encoding/obfuscation or provider-specific credential.

All selected regular files, including binary bytes, generated files and fixtures,
are scanned without an exclusion allowlist. Git submodules/links, unsupported
paths/schemas, conflicts and size/count limits block rather than silently skip.
The profile caps 2048 files, 2 MiB each, 32 MiB total, 128 distinct package versions
and 256 findings. Git blob identities bind index to working bytes; LF/no-filter
source files are the supported normal form. Ignored untracked local files and
Git history are outside this working-tree check. Extend coverage with evidence
when new provider formats or real generated assets require it.

GitHub exact-version filters supply advisory matching; this project does not
fork SemVer. All three bounded responses must succeed; any Link header or 100
rows blocks as incomplete. Withdrawn rows are validated locally because a live
source returned one despite is_withdrawn=false. Query times/URLs are retained;
raw descriptions, response bodies, headers and credentials are not reported.
Socket timeouts/size bounds do not establish a total network deadline.

Existing GH_TOKEN may authenticate canonical HTTPS metadata requests. Without
one, public reads are used by design; authentication failure never falls back.
TLS/proxy behavior remains intact, redirects are rejected, and package/compiler
processes receive their existing allowlisted environment without that token.
Cargo build scripts/procedural macros require archive/source review before a
future build profile; native Rust currently rejects external dependencies.
No universal vulnerability detection, exploitability proof or untrusted-code
sandbox is claimed. Native output/time limits retain their documented bounds.

For a separately reviewed installed-runtime stable-caret graph, use
`python3 tooling/security_review.py --project . --npm-runtime-caret --npm-runtime-peers` before the
matching materialization profile. Both reports record the profile. Root pins
remain exact; all other unsupported modes and security blockers still apply.
The scanner default remains exact-only. Repository-wide CLI/batch/CI preflights
explicitly use the caret profile to inspect both toolchains. The fixed TS
manifest bindings and its own materialization profile remain exact-only. A successful interval match
or security report never replaces fresh graph/age/byte/source/execution proof.

For a reviewed peer graph, select both `--npm-runtime-caret` and
`--npm-runtime-peers`. The report records `stable-runtime-caret-peers-v1` and
uses the same selected providers as the [peer materializer](../specifications/npm-peer-installation.md).
Optional absence selects no package. All selected versions still require fresh
advisory/age/hook review; root peers and unsupported modes reject. These flags
apply only to npm pairs in a mixed repository; Cargo inspection is unchanged.

The fixed Vue installer repeats this whole-repository review internally, including
when called directly through its public CLI. A copied graph outside the approved
root cannot consume the disposition. Fresh execution bindings share the response
used for registry graph/age/source checks and must match the verified archive.
Provided npm must match a reviewed source profile before its two disposable
no-hook/no-bin probes. The installer rechecks tools, scope, inputs and expiry
around acquisition and each native command. See the
[native Vue evidence](native-vue-evidence.md) for source profiles and actual results.
