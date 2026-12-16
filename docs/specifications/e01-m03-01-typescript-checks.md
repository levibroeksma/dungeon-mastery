# E01-M03-01 — Standalone TypeScript quality checks

Status: implementation for owner review. Partial #15; full acceptance remains open.
Build on owner merges #69 (25fa3bae) and #70 (230351f5). Follow the
[development workflow](../contributing/development-workflow.md) and
[dependency policy](../supply-chain/dependency-policy.md).

## Goal and boundary

Provide one local/CI command for reviewed standalone TypeScript: formatting,
strict type checking, bounded lint rules and native first-party tests. Use a
private source/compiler snapshot. Do not initialize the application or claim
Vue/SFC, browser, Worker, external source dependencies or full ESLint/Prettier
coverage. Keep the existing dependency gate authoritative.

The narrow bootstrap transition permits only the reviewed tool manifest/lock at
`tooling/typescript/`. Their literal SHA-256 bindings must match. All application
manifests, other locks and persistent installed dependencies remain blocked.
A structural bootstrap pass does not authorize installation or compiler execution.

## Compiler selection and execution

Node/standard libraries cannot perform strict TypeScript checking. Select the
fixed JS compiler TypeScript 6.0.3, a root dev dependency with zero selected
runtime/optional/peer dependencies. The newer 7.0.2 stable tag uses platform
packages outside the approved profile. Do not expand that profile to follow it.
Publisher development tools/overrides are unselected. No lifecycle script, package
bin, tsserver, plugin, formatter dependency or global compiler is invoked.

Primary sources, read before artifact acquisition:

- Canonical full packument: <https://registry.npmjs.org/typescript>.
- Registry publication: 2026-04-16T23:38:27.905Z; real gate time
  2026-12-16T20:11:22.563547Z, comfortably exceeding 48 hours.
- Official stable [release](https://github.com/microsoft/TypeScript/releases/tag/v6.0.3),
  immutable source commit `050880ce59e30b356b686bd3144efe24f875ebc8`.
- That source's package manifest declares Apache-2.0, Node >=14.17 and
  `./lib/typescript.js`. Preserve packaged LICENSE.txt and third-party notices.
- GitHub global version-filtered advisories and published repository advisories
  returned no entries at 2026-12-16T20:08:27Z. This is a known-advisory observation,
  not proof that the package is vulnerability-free or its build reproducible.

Reviewed input hashes are in `native_typescript.py`. The canonical tarball is
`https://registry.npmjs.org/typescript/-/typescript-6.0.3.tgz`, SRI
`sha512-y2TvuxSZPDyQakkFRPZHKFm+KKVqIisdg9/CZwm9ftvKXLP8NRWj38/ODjNbr43SsoXqNuAisEf1GdCxqWcdBw==`.
The disposable full-gate materialization yielded tar SHA-256
`33cd0ee1beaa8c9e9d15a9da836c62ddea4c34a42d7c2d349dbc80d94165d22a`
and compiler entry SHA-256
`569177652966bd528c319171c7dd22860dbf72bde116cbc4f644f1d02bb12e39`.
Independent agent review found no source/metadata/install-packet blocker.
No compiler code ran before those checks passed.

Each invocation repeats fresh metadata/graph/age and artifact-byte/archive proof,
then script-free offline npm materialization. A saved report/cache is never
approval. Load only that invocation's verified absolute compiler entry on an
existing physical Linux Node >=20, with private HOME and an allowlisted environment.
No Node preload/search/debug variables or project configuration are inherited.
A small reviewed CommonJS driver bootstraps the compiler; it needs no compiler
or package resolver to run itself. This is an explicit compiler execution role,
separate from dependency-only materialization; no install-mode bypass is added.

## Observable criteria

| Condition | Required result |
| --- | --- |
| Only regular UTF-8 .ts sources, at least one .test.ts; provided physical Node | Fresh full gate then fixed checks on a private copy; original unchanged |
| Missing tests, link, non-TS/config/package file, invalid text, unsupported tool | Reject before package installation or compiler execution |
| Manifest/lock changes or missing fresh dependency proof | Reject before compiler execution; no cache/global fallback |
| Valid fixture repeated unchanged | Both complete actual compiler/test routes pass with input/artifact evidence |
| Formatting change needed | Format stage fails without rewriting source |
| Invalid strict typing | Typecheck fails |
| Unused local/parameter or explicit any/assertion/non-null/suppression | Lint fails |
| Failing emitted first-party assertion | Node native test stage fails |
| Compiler/source inputs change during checks | Reject; do not publish success |

Use ES2022/Node16, strict:true, no implicit global @types, verified standard
libraries only. LanguageService.getFormattingEditsForDocument supplies check-only
2-space/LF/semicolon formatting. Compiler unused/return/fallthrough flags and AST
rules supplement type checking; they are not general semantic validation or a
proof that no inferred any flows from platform APIs such as JSON.parse. Compiler
and language-service host reads admit only snapshot sources and verified library
.d.ts files; static imports/exports must resolve to supplied relative sources. Source reference
directives, ambient/external module declarations, CommonJS require and dynamic
imports are rejected. Arbitrary first-party JavaScript effects are still not sandboxed.

## Verification and limits

The initial boundary test failed because native_typescript did not exist.
Review regressions reproduced late Node18 rejection (installation had already
been called) and acceptance of a source-selected DOM library. Both were fixed.
The final real route covers two repeated valid fixtures and thirteen failures:
format, wrong type, unused local, explicit any, cast, non-null, implicit any,
suppression, extra library, reference directive, outside/ambient import and
runtime assertion. All originals stay byte-identical. Shared capture extraction
had failing exit/cap/timeout/decode tests before implementation; its installer
hash regression failed before native_process.py was included in gate evidence.
Four disposable structural assertions pass: only the bound pair is accepted;
an unexpected manifest, changed tool lock and persistent node_modules reject.
The 178 dependency-free tooling tests pass; actual npm installer/selection
fixtures also run locally. Physical Cargo is absent locally; actual Rust/Cargo
verification remains a real CI requirement, not a local success claim.
Run Python boundary tests separately from real compiler fixtures. CI/local use
the same check_typescript/CLI boundary; CI must run actual positive and negative
fixtures, not only mocked Python tests. Record final commands and current-head
CI in the PR. Owner acceptance remains pending.

Native output stays in private files and is not forwarded. A timeout and
post-exit output-size check bound normal execution/memory; they are not a live
disk quota. First-party emitted tests execute code with this user's permissions.
This is not an untrusted-code or network sandbox. No production data, new paid
resources, deployment, package resolver, Vue application or Rust tool installation.
