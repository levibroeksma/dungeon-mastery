# E01-M04-02 — Selected-version metadata validation

Status: partial implementation for draft review; issue #21 stays open.
Parent policy: #46, docs/e01-m04-01-dependency-policy at 38db64b9. The owner
explicitly permits this dependent draft before the parent merge. Follow the
[dependency policy](../supply-chain/dependency-policy.md); do not change branch
policy here. Parent review/merge and verified retargeting remain root tasks.

## Scope and public API

A Python standard-library-only pure API validates caller-supplied synthetic or
parsed registry documents. `validate_npm_version` reads npm packument name,
versions[version].name/version and time[version]. `validate_cargo_version` reads
the Cargo version endpoint's version.crate/num/created_at/yanked fields.
Both take exact package/version, declared registry_url and explicit checked_at.
`Candidate` selects ecosystem/inputs; `validate_selected_versions` checks every
selected entry and returns a tuple of immutable `VersionMetadata` records.
`MetadataRejected` is a ValueError for missing/malformed/unsupported evidence.

## Acceptance criteria

| ID | Condition | Expected result |
| --- | --- | --- |
| META-1 | Registry document names an exact candidate | Package/version must match; no ranges/tags or package-level modified-time substitution |
| META-2 | Caller declares registry origin | Only canonical HTTPS registry.npmjs.org or crates.io for its ecosystem; no credentials, alternate port/path/query/fragment |
| META-3 | Publication/check times supplied | Require aware instants, normalize UTC; missing/naive/malformed/future publication, RFC3339 unknown offset -00:00 or invalid clock rejects |
| META-4 | Candidate age | 47h59 fails and 48h00 passes the age predicate without rounding; offsets preserve the instant |
| META-5 | Selected set includes a young transitive candidate | Reject the entire selected set; empty/unsupported/malformed sets reject |
| META-6 | API returns metadata | No safe/install-approved/complete-graph flag or package execution |

## Verification and explicit limits

Synthetic fixtures use real npm packument/time/version and Cargo version-response
shapes; they are not live registry evidence. Meaningful stdlib unittest cases
first fail before implementation, then pass. The API/tests make no network
calls and download/execute no packages. A dedicated read-only CI job checks out
the immutable PR revision and runs these stdlib tests without third-party
Actions. No resolver, install wrapper, bypass flag or AGENTS change.

A declared registry_url plus a dictionary does not prove transport origin or
publication authenticity. Parsed metadata is not provenance or installation
authorization. Selected entries are not proof of complete direct/transitive,
build/dev/optional/feature/platform coverage. Graph resolution, lockfile/input
binding, real registry transport/failure handling, artifact integrity and
install-path integration remain unimplemented #21 work. Package changes remain
blocked until the complete pre-install gate is proven; do not close #21 for this
slice. No product, data/schema, resource, deployment, cost or feature-flag change.
