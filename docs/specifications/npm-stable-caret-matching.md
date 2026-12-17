# Stable npm requirement comparison for the Vue check prerequisite

Status: implementation for owner review. Partial #15; no dependency approval.
Base: main9f84c136, owner-merged #71. Independent of open #72; no shared edits.
Follow the [dependency policy](../supply-chain/dependency-policy.md) and
[development workflow](../contributing/development-workflow.md).

## Concrete need and scope

Metadata-only inspection at 2026-12-17T02:20:55.650351Z found
`@vue/compiler-sfc@3.5.47`, published2026-12-03T07:10:07.977Z, MIT, official
vuejs/core source commit4d464dc86a2861b6bc2aff36c3a5850ccb2d3f7c. Its runtime
declarations include exact Vue3.5.47 and full stable carets: @babel/parser^7.29.12,
estree-walker^2.0.2, magic-string^0.30.21, postcss^8.5.32, source-map-js^1.3.0.
Canonical source: <https://registry.npmjs.org/%40vue%2Fcompiler-sfc>.
At the recorded baseline the exact-only fetch_npm_declared_package call rejected
those runtime requirements before artifacts. That remains the strict-default behavior.
Inspected caret lower-bound records are observations, not resolution/selection
or proof of a complete admissible graph. No package candidate is approved here.

Add one pure comparator for a supplied, already exact stable candidate against
an exact stable requirement or full stable caret. It neither selects a version
nor contacts a registry, reads a lock, changes the gate or authorizes an install.
No resolver/general SemVer engine, dependency/tool install or product feature.

Primary semantics: [npm/node-semver v7.7.3 README](https://github.com/npm/node-semver/blob/a25789b09b1192fa8414c35f2cd679ae2e1d5192/README.md#caret-ranges-123-025-004).
Keep existing canonical version validation; this comparison profile excludes
prerelease/build forms, partials, whitespace, wildcards, tilde, OR/comparators,
URLs, aliases and git/workspace sources. Inputs are bounded to npm's documented
256-character/JavaScript-safe-integer version profile (see the same immutable
[constants](https://github.com/npm/node-semver/blob/a25789b09b1192fa8414c35f2cd679ae2e1d5192/internal/constants.js)
and [SemVer constructor](https://github.com/npm/node-semver/blob/a25789b09b1192fa8414c35f2cd679ae2e1d5192/classes/semver.js)). A caret whose exclusive
upper-bound component cannot be represented safely is unsupported and rejects.

## Acceptance criteria

| Input | Result |
| --- | --- |
| Exact stable requirement/candidate | True only for the same version |
| ^M.m.p with M>0 | Inclusive minimum, same major; next major excluded |
| ^0.m.p with m>0 | Inclusive minimum, same zero major/minor; next minor excluded |
| ^0.0.p | Only that stable patch; next patch excluded |
| Valid stable candidate outside interval | False; no candidate replacement |
| Unsupported/malformed/oversized/unsafe numeric input | Explicit rejection, never a guessed match |
| Existing root or installed caret through current gate | Still rejects under the existing exact-only profile |

Use independently expected lower/upper/wrong-major/zero-major tables, malformed
forms and large-number boundaries. Preserve every existing gate test and run
actual existing native CI. Tests use synthetic version strings only; publication
age, source, graph completeness, integrity and execution approval are not proved
by this function.

## Required follow-up before enabling carets

A separate complete change must apply this one comparison consistently to locked
nearest-candidate edges, canonical registry correlation and verified archive
declarations, with declaration equality/extra/missing/orphan checks. Keep root
pins exact and all unimplemented peer/optional/workspace/source/target modes
blocked. Prove fixed-lock reproduction and negative mismatch/young/byte cases
through actual disposable offline npm before any real package change. Preserve
#72's security preflight and all remaining source/48-hour/graph/byte controls.
The [integration specification](npm-runtime-caret-integration.md) records the
separate opt-in profile and its evidence. The default remains exact-only;
comparison or synthetic proof alone does not authorize a real package graph.

## Evidence

Initial public-boundary tests failed with a missing module. After implementation,
all seven focused tests and all185 existing/new tooling tests passed; bootstrap
and whitespace assertions passed. Independent reviewers found no substantive
issue: one verified the pinned npm source/limits and ran seven focused tests;
one ran29 relevant tests and8000 independent interval comparisons. These are
bounded evidence, not full SemVer or graph/registry/native approval. Existing
installed/root range rejections remain in the unchanged gate suites. Record
current-head native CI and owner review in the PR; #15 remains open.
