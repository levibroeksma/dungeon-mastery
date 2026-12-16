# E01-M04-02 — Match supplied artifact bytes to declared checksums

Partial #21. Root base main after #61; independent of pending Cargo registry
comparison #62. Reuse the accepted canonical artifact-declaration validator.
Follow the [dependency policy](../supply-chain/dependency-policy.md).

## Contract

`match_artifact_bytes(ecosystem, package, version, source, integrity, body)` accepts
an immutable bytes object already supplied by its caller. Validate the exact
candidate/source/declaration, hash those bytes and compare the declared digest.
Return immutable identity/declaration, byte count and SHA-256 binding only when
all checks pass. Return no payload, approval flag or installation capability.

| Criterion | Required result |
| --- | --- |
| BYTES-1 | npm SHA-512 SRI or Cargo SHA-256 matches the exact supplied bytes; empty bytes are valid only with their matching digest |
| BYTES-2 | Corrupted/truncated/appended bytes or mismatched/malformed/unsupported declaration reject with a typed sanitized error |
| BYTES-3 | Require plain-string candidate/declaration fields and reuse canonical source/name/version/integrity rules; do not duplicate validators or accept alternate algorithms/mirrors |
| BYTES-4 | Require an exact immutable bytes object and cap hashing at 16 MiB; reject mutable views/subclasses and oversized values before hashing |
| BYTES-5 | Result retains the candidate, canonical declaration, count and SHA-256 of the exact bytes; it is neither publisher attestation nor install permission |

The 16 MiB ceiling is a conservative in-memory inspection limit, not a registry
limit or download defense: the caller has already allocated the supplied bytes.
Larger artifacts conservatively reject; no streaming/downloader is introduced.
Compare bytes as received, not extracted/normalized content. Matching an empty
or non-archive buffer is checksum equality, not proof of a valid npm/Cargo archive.

## Verification and limits

Use synthetic buffers and fixed SHA-256/SHA-512 known-answer vectors for `abc`
and empty bytes. Add byte-corruption, declaration/type/boundary cases and immutable
result assertions. Run focused/full tooling tests, bootstrap, scoped links/fences,
identifier validation and actual CI. Three new files only: spec, module and tests.

No real package/artifact is downloaded, read, unpacked, executed or installed.
No filesystem/network I/O, archive parser, resolver, cache, feature flag, product,
resource/deployment/cost, migration, dependency or local ID. Caller-supplied hashes
are not trusted metadata or complete graph proof. Consumers must later bind this
result to accepted current manifest/lock/registry/mode evidence and installation
paths; this primitive cannot waive pre-download or pre-install requirements.
#21 remains open and all package changes remain blocked.
