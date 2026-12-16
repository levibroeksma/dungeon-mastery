# E01-M04-02 — Compare locked declarations with registry metadata

Status: partial dependent draft; #21 remains open. Parent #51 at 87709294,
branch test/e01-m04-02-lock-inventory; root main via #49/#48/#46.
Follow the [dependency policy](../supply-chain/dependency-policy.md).

## Scope and acceptance

Use one bounded metadata response for both publication/identity checks and
registry-declared artifact information. Compare every supported locked entry
against those declarations without downloading artifacts or authorizing install.

| ID | Condition | Required result |
| --- | --- | --- |
| BIND-1 | Strict artifact lookup requested | Existing canonical transport and 48-hour check plus npm dist.tarball/integrity or Cargo version checksum from the same response; exactly one metadata request |
| BIND-2 | Declaration missing/unsupported | Typed sanitized rejection for malformed source/checksum or absent data; shared pure syntax validation with lock parser |
| BIND-3 | Manifest/lock supplied | Reparse supported inputs, retain exact hashes and compare every present location's package/version/ecosystem/source/integrity |
| BIND-4 | Repeated locked candidate | Reuse one lookup only within this call; still compare every location and reject conflicting declarations |
| BIND-5 | Lookup/evidence fails | No partial success result; reject mismatched identity/origin/time or a selected mismatch/error |
| BIND-6 | Comparisons pass | Return immutable input/inventory/comparison evidence, not complete-graph, artifact-content verification or installation approval |

## Verification and limits

Hermetic red–green tests cover one-response extraction, missing/changed npm and
Cargo declarations, altered locked checksums/source, repeated candidates, input
binding and failure propagation. Run the existing tooling suite and read-only
CI. No live registry or artifact call is made in this task. The age-only lookup
remains compatible; the new strict lookup is a separate public operation.

HTTPS metadata trust/size/socket-timeout limits remain as in the
[registry reader](e01-m04-02-registry.md). Declared matching hashes do not prove
artifact bytes, complete graph/target/feature/range resolution or trusted stored
evidence. Production defaults use the strict canonical lookup; an injected
lookup is for controlled testing, not an external approval/evidence upload API.
No installer, evidence-cache reuse, resolver, package, resource, deployment,
migration, cost, feature flag or global ID. Package changes remain blocked until
full #21 graph/proof/install-path integration and human acceptance.
