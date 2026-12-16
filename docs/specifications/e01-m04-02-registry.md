# E01-M04-02 — Bounded registry metadata transport

Status: partial implementation for dependent draft review; #21 stays open.
Parent: draft #48, test/e01-m04-02-metadata-core at 969b48c8; root main.
The owner's stacked-work decision permits this draft before its parents merge.
Follow the [dependency policy](../supply-chain/dependency-policy.md) and
[metadata-core specification](e01-m04-02-metadata.md).

## Scope and acceptance

Add a standard-library metadata-only HTTPS reader for the canonical npm
packument and Cargo exact-version endpoints, composing the existing metadata
checks. Expose the shared pure identifier/clock validators publicly instead of copying
their predicates or importing private helpers. No installer/resolver.

| ID | Condition | Required result |
| --- | --- | --- |
| REG-1 | Lookup requested | Validate supported ecosystem/name/exact version before I/O; encode scoped/npm and Cargo path segments; no caller-provided origin or URL |
| REG-2 | HTTP lookup | GET canonical HTTPS endpoint with JSON/identity encoding; default TLS verification and inherited proxy/CA; no registry credentials or token/header lookup |
| REG-3 | Response differs | Reject every redirect before following, unexpected final URL, non-200, wrong media/charset/encoding, oversized or malformed length/body |
| REG-4 | JSON/errors | Reject malformed/non-object/duplicate-key/non-finite JSON and transport errors with typed sanitized failures, no response body/secret/exception text |
| REG-5 | Metadata received | Apply existing candidate/publication/48-hour checks using aware real UTC retrieval time; evidence binds endpoint, time and immutable selected-version metadata |
| REG-6 | Verification completes | Hermetic CI proves request/failure behavior without live network; separately reported metadata-only observations grant no package, resolver, complete-graph or installation approval |

## Bounds and evidence

Requests use a 15-second socket timeout, a 16 MiB canonical npm packument cap
and a 2 MiB Cargo/default cap; missing length still uses the selected bounded read.
The [budget amendment](e01-m04-02-npm-metadata-budget.md) records the current
per-origin decision; the original slice evidence below remains historical. The socket timeout is not a whole-lookup wall-clock deadline.
Oversized npm packuments and unsupported legacy name forms fail closed rather
than automatically expanding limits. No redirect, retry, cache or alternate mirror.
A captured/injected clock supports deterministic tests; production defaults to
real aware UTC. A backward clock rejects the lookup. Source evidence trusts the
normal HTTPS/proxy/CA boundary; no independent registry signature proof is added.

The read-only test workflow runs all dependency tests. Synthetic HTTP/JSON
fixtures and red–green tests exercise headers/paths, failures and metadata
composition without network. Check all existing tooling tests, bootstrap,
links/scope and unchanged parent documents. No third-party Action or dependency.

Complete safe graph resolution, lock/input/integrity binding, frozen-lock
reproduction and install-path enforcement remain unimplemented. No package
change is approved; this slice does not close #21. No product feature, schema,
data migration, resource, cost, deployment, flag or global ID allocation.
