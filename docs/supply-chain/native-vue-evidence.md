# Native Vue acceptance evidence

Task: #15. Specification: [native Vue checks](../specifications/native-vue-checks.md).
The owner-approved [decision #79](reviews/vue-typecheck/README.md) expires at
2026-12-24T13:33:20Z. This record is evidence, never a reusable execution permit.

## Reviewed provided npm mode

Independent read-only review inspected the physical local npm source and official
immutable upstream source before candidate acquisition. Root lifecycle calls
are guarded by `!ignoreScripts`; Arborist returns when scripts and bin links
are disabled. Only these reviewed source profiles are supported:

| npm | Immutable npm/cli registry gitHead | ci.js SHA256 | Arborist rebuild.js SHA256 |
| --- | --- | --- | --- |
| 11.19.1 | d63a975ce3c1219752519b7fb68bdc03faa767c0 | fb9ed5eb26d841dfcdf8cffaa3c33be3edda6ee27797b5db5ccbfbaba86e4315 | 31cff57da873a9b2ce1fd16fbb6ce7d68108ce2bae628ca43b5772ab5ee5336c |
| 10.9.9 | 745d8d90b5403110d26ba332ba83d8c5a51f0578 | 76cacc0ed9bbee8a7c1e5d5656201403a4dd688d31ee141b531c9e85a7e75e9e | 7c84a15c1946e9b32774c930a3241e55ad9e2a5b77d5864c2b753235a665ac5e |

`npm_qualification.py` also binds their exact package.json and launcher bytes,
checks Node engine compatibility, and records/rechecks the whole physical npm
tree and Node hash throughout each invocation. Unknown versions or changed
reviewed files block before probes. No package manager is downloaded or updated.
The source review does not attest a reproducible distribution build or prove the
safety of every supplied tool. The provided tool's environment provenance remains
part of the existing threat model.

The local provided npm 11.19.1 matches those source files. Two fresh generated
first-party probes passed: private HOME/cache/workspace, root dev selection,
offline mode, hooks/bin links disabled, frozen inputs and exact payload bytes.
Launcher SHA256: 8e5f6f3429f8cdbe693cdc29904e9d5a7b127a494bd15c804bd54c7403bfcbe7.
Whole npm tree: c03af8df58c2c79ba1e7ee143103ec9368ae6ea597505631c8eafbd954b376ee.
Physical Node 24.22.3: acbe4b8d9153b841ed0697cbfc4f93e767386620edb745ab9358306c0a6f31aa.
These are observations, not portable serialized approvals.

## Implementation and review

Red–Green tests cover exact scope, every graph context, source/SRI/command drift,
unknown or missing hooks, implicit gyp, missing physical proof, expiry crossing,
changed tool/input/result bytes and direct-CLI scope/preflight bypasses. The fixed
installer performs its own fresh repository security review and rechecks before
and after acquisition and each native subprocess. Copied approved candidates
outside the fixed root stay blocked. Original findings and dispositions remain
visible. Other advisories/findings have no exception.

Independent review found and corrected missing npm source-profile constraints,
direct installer preflight/scope gaps, and Vue template/expiry escapes. The
coordinator integrates one complete task PR; subagent results do not substitute
for owner review or merge.

## Actual candidate and native scenarios

The first dependency-only production materialization passed with 39 exact
artifacts, two retained disabled-hook dispositions and no other findings.
Security review completed at 2026-12-17T23:21:03.569092Z. Minimum publication age
at registry comparison was 262.522 hours. The corrected native batch repeated
fresh review at 2026-12-17T23:34:22.962928Z and the entire materialization gate.
All 117 exact-version advisory queries succeeded in each review.

The two independently fresh installations have identical artifact SHA256 tuples
and all **1,282 compiler files** match. Payload fingerprint: SHA256 of UTF-8
`json.dumps(relative_path_to_file_sha256, sort_keys=True)`:
`7f8e0515d4c7e252df7ddabd39106e9de20c9c7fd0f1e73e1d94ee8f4e8af7ab`.
The second installation was not a cached-permit reuse of the first.

| Actual command / assertion | Observed result |
| --- | --- |
| `python3 -m unittest discover -s tooling/tests -v` | 322 tests pass; boundary tests use no external package execution |
| `python3 tooling/tests/test_native_typescript.py` | 2 positives and 13 negatives pass with real TypeScript 6.0.3 |
| `python3 tooling/tests/test_native_vue.py` | 6 positives and 21 exact-stage negatives pass; 265.700 seconds |
| `sh tooling/verify-bootstrap.sh` | Three literal-bound tool-only pairs; application package setup remains blocked |
| CI command assertions | Existing job runs full discovery once, plus actual Rust/TS/Vue and npm/Cargo fixture routes |

Vue positives include unchanged/repeated SFCs, a generic component, simple v-for,
ordinary root comment and quoted attribute text. Negatives prove script/template/
props/events errors, explicit-any/casts/non-null, suppression/generic comments,
root compiler-option overrides, custom directives, v-pre including argument and
modifier variants, alias escapes, formatting and a failing pure logic test.
Assertions require the exact failing stage; integrity/expiry failures terminate
the whole invocation and cannot masquerade as successful negative fixtures.

The initial native run caught three malformed formatting fixtures and a consumed
v-pre marker that the mocked suite could not detect. A separately fresh, gated
public TypeScript formatter probe identified missing type-member semicolons.
The fixtures and marker detection were corrected; the complete native command
then passed. No strictness or expected typing/test failure was weakened.

Actual-byte review covered vue-tsc, Volar's intentional TypeScript compiler
source transformation/loading, Vue configuration/plugin defaults, VSCode URI's
self-contained URI/path implementation and CSSType declarations. It found root
SFC compiler-option comments; the driver now rejects them before typechecking.
No Vue application/hook/bin was executed. Key entry SHA256:

- vue-tsc/index.js: `23a3cbf9558e494a43fd7f0957ee06a69ab4adb8af6498393f897c7fea26db6a`.
- Volar runTsc.js: `f54ae46d7234cb8f9fc2b6d717cb1ad81a4007e93a86b077eae8eda32b239688`.
- vscode-uri/lib/umd/index.js: `e3d74b5b62d5b58591240f96028d5ac8f3a7b759db97630d136c551db0378039`.
- csstype/index.d.ts: `d6fdd3074ba01fc8aff89a11055a33516aff7a42a3599fc0e7dce64047a5e3fd`.

A read-only fresh-context scenario selected root/affected canonical instructions,
kept one working-task PR, rejected cached proof/copied roots/direct npm/npx and
auto-merge, and preserved identity, fresh gates, separate byte execution review,
expiry and owner-only merge. Historical proposal headings do not reopen the
recorded #79 decision. This sample does not prove deterministic agent behavior
or a vendor's instruction loader.

Current-head GitHub CI and owner review/merge remain pending at publication.

No product feature, application execution, paid resource, infrastructure or
deployment is part of this change. Local Rust is not claimed when Cargo is absent;
the existing real CI command remains authoritative for that physical route.
