# Bootstrap dependency threat model and tool inventory

Status: prepared for M04-01 owner review. Policy:
[dependency acceptance](dependency-policy.md); specification:
[E01-M04-01](../specifications/e01-m04-01.md).

## Assets, boundaries and threats

Protect repository/lockfile integrity, project credentials, build/runtime output
and tenant data. The registry/maintainer, artifact CDN, tool distributor, plugin
source and downloaded code are separate trust boundaries. A compromised old
package can pass a 48-hour age check; no single check proves that code is safe.

| Threat / entry point | Required control / remaining limit |
| --- | --- |
| Hallucinated package, typosquatting or lookalike registry | Exact source/name/version and trusted metadata; spelling/version familiarity alone is insufficient |
| Compromised maintainer/registry/artifact or swapped payload | Origin plus locked integrity, change/finding review and minimal execution privileges; age is only a delay, not a safety guarantee |
| Young transitive/build/dev or target-specific code hidden behind an old parent | Complete resolved graph with exact versions/features/modes and age proof for every selected entry |
| Mutable source/tag or resolver silently changes graph | Immutable source/lock hashes and proof bound to actual inputs; reject an unreviewed alternate source |
| Package scripts, macros, native builds or installer fetch a second executable | Review code/execution mode and all downloads before execution; one disabled script hook does not cover every code path |
| Bootstrap checker installs its own unvalidated library | Implement the gate itself using already provided, reviewed tooling/standard library; no self-exemption or install-first bootstrap |
| Missing/forged metadata, registry outage or clock ambiguity | Fail closed; do not infer age or silently reuse mismatched evidence |
| Cache/prior green run is mistaken for current proof | Bind graph, tools, targets/features and integrity to the evidence; specify safe frozen-lock reuse explicitly |
| Token-bearing build/plugin or compromised CI Action | Least privilege, secret separation, immutable reviewed provenance; no logs/files containing tokens |
| Toolchain/version-manager shim downloads on a version probe | Discover paths first; do not invoke setup/update/download behavior as inventory |

## Observed pre-existing tooling

Read-only observation in the selected Cloud environment on 2026-12-15 UTC:
existing Git/Python/GitHub CLI/Bash versions were queried; command discovery and
path resolution were used for the other entries. No setup script, package
manager resolution/install, version-manager download, build or registry lookup
was run. The project identity guard passed for the configured project account,
local author/committer, verified email and intended origin before edits.

| Tool | Observation | Trust/provenance limit |
| --- | --- | --- |
| Git 2.56.1 | Existing executable; direct version query succeeds | Version output is not provenance; binary hash/origin/signature not independently attested here |
| Python 3.12.14 | Existing interpreter running standard-library document checks | Runtime availability/version observed; distribution provenance not independently attested here |
| GitHub CLI 2.46.0 | Existing executable; reports Debian 2.46.0-3 build | Self-reported packaging is not an independent installation attestation |
| Bash 5.2.37 and POSIX sh/dash | Existing shell executables discovered; Bash version queried | No fresh package provenance or shell-package approval established |
| Node/npm | Existing runtime/npm paths discovered, not executed or version-resolved | Versions, provenance and lifecycle behavior not verified by this inventory |
| Cargo/rustc/rustup | Not found on PATH | No Rust setup is performed or authorized by this absence |

This records availability, not a blanket claim that every pre-existing binary
is trusted for future install/build operations. Current permitted repository,
identity and standard-library document checks use the supplied environment;
new tools still need explicit provenance/pre-install evidence. Do not replace
missing tooling by fetching a checker, installer or version-manager bootstrap.
Inventory/attestation must be refreshed when the environment/tool set changes.
No machine-specific secret, account configuration or installation credential is
needed in the public record.

## Gate bootstrap and non-package tools

M04-02 must bootstrap using the already provided minimal tool set, with reviewed
repository code and standard-library functionality where sufficient. A checker
library, scanner, resolver plugin or helper executable is itself a dependency;
the gate itself has no privilege to install it before validation. Metadata-only
resolution must be demonstrated and tested, not inferred from a CLI flag. If
that cannot be achieved safely, the dependency change remains blocked and the
concrete limitation is reported rather than worked around.

Toolchain components, package-manager replacements, plugins and GitHub Actions
also require reviewed authoritative distribution/source, exact immutable version
or revision, reliable release/publication evidence, integrity/verification where
available, execution permissions and any downloads or transitive components.
Network allowlisting is connectivity, not provenance approval. An arbitrary git
commit date does not substitute for a trustworthy publication timestamp.
For an unsupported source/tool class, specify its verifiable pre-install path
before acquiring or running it; do not exempt it by calling it bootstrap tooling.
This inventory selects no new toolchain, plugin, action or dependency version.

## Review and later executable proof

Review the policy's evidence packet, observed-versus-unknown tool inventory,
privilege boundaries and proposed emergency procedure together. This task does
not implement the gate. M04-02 must demonstrate old direct/young transitive
rejection, unknown version/source, missing/unreliable/future time, 47h59m versus
48h00m, malformed/unavailable registry, changed graph/target/integrity and safe
unchanged-lock reproduction before installation paths are permitted. Test with
synthetic metadata/graphs and no actual package execution during negative proof.

No dependency approval, working registry integration, vulnerability tool,
installation command, paid resource or deployment is claimed by this document.
