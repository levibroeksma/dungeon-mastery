# Proposed exception: disabled Vue toolchain publication hooks

Decision status: **approved by the owner in PR #79**. Approved head
`012c7167190778f115d9dee6fbddd0fb4d9c213c`; `levibroeksma` merged it at
2026-12-17T16:14:51Z as `216d2b4bd5f8548876157042e59542765bef73c5`.
The PR explicitly defined owner merge as approval of this exact scope and expiry;
no declining or proposal-only comments/reviews were present on verification.
The proposal below is retained as decision history. Implementation and the
separate compiler execution role are specified in
[the native Vue task](../../../specifications/native-vue-checks.md).
A merged decision or historical metadata report is never installation proof.
Owner: `levibroeksma`. Related #15; follows owner-merged PRs #77 and #78.
Base: main `78fdbcf2140ef12c10e672c7d05ed2fd4aad3aa1`.

## Decision requested

Approve a future, separately reviewed disposition for exactly the two disabled
`prepublish` declarations below in this exact Vue typechecking candidate graph.
The permitted operation is fresh security metadata review followed by fixed
script-free offline npm materialization. Hooks and bin links stay disabled.
No hook, publisher build/test dependency, package bin, compiler or application
execution is authorized by this proposal. No code or gate setting changes here.

The [coding standards](../../../contributing/coding-standards.md#functional-overrides-and-security-exceptions)
require: “A security exception needs explicit owner approval before implementation”.
The [security procedure](../../security-review.md#disposition-and-exceptions)
requires source/mode review and a separately reviewed implementation after any
approval. Its active hook findings currently block this graph. Explicit owner
approval of this proposal, including its scope and expiry, must be recorded with
actor/time/PR evidence before implementing a disposition. If declined, keep the
candidate blocked and wait for an acceptable hook-free graph or another owner
choice. A green documentation CI does not approve packages or waive findings.

## Exact review inputs and proposed limits

The adjacent [manifest](manifest.json) and [lock](lock.json) are prospective review
inputs. No toolchain or installer reads them as project dependencies. Moving
these bytes into an active package root is a separately reviewed package change.
They make the proposed graph reviewable; they are not saved installation proof.

- Manifest SHA256: `f55420f9f1bbbade6e3102213b12555874132401b3f1f0af5dc87ec92966bd2b`.
- Lock SHA256: `f0e61d8d2eb23fa881364e37940add0eba9310db36612c05080be033e9f33a34`.
- Exact dev roots: vue-tsc 3.4.1, Vue 3.5.47 and TypeScript 6.0.3.
- Intended active root, if later implemented: `tooling/vue-typecheck` only.
- Use the existing [gated installer](../../locked-installation.md) and
  [peer profile](../../../specifications/npm-peer-installation.md). Before any
  future disposition is consumed, identify the provided physical npm
  (version/path/hash) and qualify the fixed mode against reviewed source behavior
  and disposable no-hook/no-bin fixtures. Local npm 11.19.1 is an observation,
  not universal tool approval. Never fetch/update a manager to bypass missing proof.
- Gate profile: `stable-runtime-caret-peers-v1`; physical Linux npm, private fresh
  cache/HOME/workspace, offline, include root dev, `--ignore-scripts`,
  `--bin-links=false`, allowlisted environment without project credentials.
- Proposed expiry: **2026-12-24T13:33:20Z**. No automatic renewal. Remove
  the disposition earlier when the bounded qualification no longer needs it;
  any continuing use after expiry requires a new owner decision.
- Any package/version, source, SRI, hook kind/command, graph/input hash, role,
  mode or target change invalidates this scope. Stop rather than broaden it.
- All age ≥48h, complete graph/peer, fresh advisory/source, archive/byte, strict
  JSON, frozen-lock and native-result checks remain mandatory on every call.
  Unknown hooks/gyp, other advisories, missing proof and expired approval block.
- Future implementation must retain the finding and its explicit disposition
  in evidence, match every relevant graph context and reject drift before
  acquisition/native execution. No arbitrary allow-hook or disable-scan flag.

| Package / hook | Exact declared SHA512 SRI | Exact hook command SHA256 |
| --- | --- | --- |
| `csstype@3.2.4` / `prepublish` | `sha512-PoKaoPzQapnEoqUSnHx1u6W6ku8CVEgKsnpmmzU3m1nwkidpPBQ8V/Zq2+bWNrsOKoKLwTGdbx6xF7BXP1zLVQ==` | `c32e050b1a0fb2efe26c8a60c409c77e020d1c5b59ad4875331b83d9fccb6f0b` |
| `vscode-uri@3.0.8` / `prepublish` | `sha512-AyFQ0EVmsOZOlAnxoFOGOq1SQDWAB7C6aqMGS23svWAllfOaxbuFvcT8D1i8z3Gyn8fraVeZNNmN6e9bxxXkKw==` | `3b21d7418ecb202247acdb1480fdaba36c17f86911ca08dd70da4e7599d72ad3` |

[Exact reviewed hook strings](hook-commands.json) are retained for independent
review. Each command hash is SHA256 of the UTF-8 bytes of the decoded JSON
script string, without trimming, normalization or an added newline. They were
re-fetched from the immutable source manifests and matched the observed registry
command hashes; retaining them does not execute them.

Canonical artifacts: <https://registry.npmjs.org/csstype/-/csstype-3.2.4.tgz>
and <https://registry.npmjs.org/vscode-uri/-/vscode-uri-3.0.8.tgz>.
These are metadata-declared bindings; no artifact was acquired or byte-verified.

## Why a decision is needed

Official Vue typings require CSSType; Volar's TypeScript integration requires
VSCode URI. At 2026-12-17T13:33:20Z, the full canonical packuments offered only
CSSType 3.2.4 satisfying `^3.2.4`; it declares `prepublish`. All compatible stable
VSCode URI versions observed for `^3.0.8` (3.0.8, 3.1.0, 3.2.0) were aged ≥48h
and also declared `prepublish`. No hook-free compatible alternative was found.
Do not choose incompatible old types or substitute handwritten Vue typing.

CSSType's [official 3.2.4 manifest](https://github.com/frenic/csstype/blob/594e26b6207be911d960020584cc0bbc28e2e464/package.json)
contains a publication hook that installs two publisher test-fixture dependency
graphs. Running it would fetch unvalidated dependencies. Its intended consumer
role is declarations (`index.d.ts`), not a JS runtime import. Advertised files
and later archive/consumer behavior still require verification.

VSCode URI's [official 3.0.8 manifest](https://github.com/microsoft/vscode-uri/blob/53e4ca6263f2e4ddc35f5360c62bc1b1d30f27dd/package.json)
contains a publication hook that builds a production webpack bundle. Its expected
runtime entry is `lib/umd/index.js`; source exports URI/Utils and uses internal
helpers plus Node's built-in path. Source inspection is not verification of
published bundle bytes or all runtime side effects. Any later compiler role
needs a separate byte-bound execution review.

Pinned npm source explains the proposed disabled mode:
[ci.js](https://github.com/npm/cli/blob/3acf9a784798094a5feb43c2e1898429dd667cb6/lib/commands/ci.js#L113)
guards root lifecycle calls behind `!ignoreScripts`, and
[Arborist rebuild](https://github.com/npm/cli/blob/3acf9a784798094a5feb43c2e1898429dd667cb6/workspaces/arborist/lib/arborist/rebuild.js#L37)
returns before rebuilding when scripts and bin links are disabled. The hook
scanner deliberately reports declarations even when a mode skips them. This
source evidence supports a proposed disposition; it does not grant one.

## Residual risk, conditions and rollback

Old packages can be compromised. Empty advisory results, trusted metadata and
upstream corroboration are not safety or reproducible-build attestations. A
malicious bundle, wrong execution boundary or accidentally enabled script could
still cause harm. Clean environment/private HOME is not a filesystem sandbox.
The proposed disposition covers these disabled declarations only; the fixed
mode must never run the hooks or acquire publisher test/build dependencies.

A separate implementation must prove unknown package/version/SRI/command/hook,
extra findings, graph/role drift and expiry all fail before acquisition; prove
scripts/bin links remain disabled; and repeat native byte/result negatives.
Then re-run all fresh proof at the real boundary. Compiler loading remains a
separate reviewed scope. This document and its observations cannot be used as
an offline/cache permit.

On expiry, drift, advisory or script-enablement: invalidate the disposition,
stop affected acquisition/execution and discard only owned disposable results.
Remove the disposition when a verified hook-free compatible graph replaces it.
Do not enable scripts to repair a failure or change package versions silently.
Before owner approval and separately reviewed implementation, remain blocked.

## Complete metadata observation, not installation approval

At 2026-12-17T13:32:01.822654Z the exact candidate passed fresh canonical registry
binding: **39 packages, 67 total edges (63 normal, 4 peer)**, with no omitted or
orphan entries. Raw declarations match this lock. All 39 publication ages passed
≥48h using real UTC. All 117 exact-version reviewed/unreviewed/malware advisory
queries completed without active findings at 13:32:00–13:33:15 UTC. The two hook
findings above still block admission. This is a timed observation, not reusable
approval, verified archive bytes or a real combined Vue fixture result.

Licences: 35 MIT and one each ISC, BSD-2-Clause, BSD-3-Clause, Apache-2.0; retain
notices. Every explicit engine admits the provided Node 24; unspecified engines
are not compatibility proof. No bridge or publisher test/dev dependencies were
selected. Volar's immutable source tests plain TypeScript 6.0.3, but our actual
positive/negative script/template/props/events checks are still required.

CSSType's npm gitHead has the previous 3.2.3 manifest; the official 3.2.4 commit
linked above corroborates the exact version/MIT and reviewed hook. Picocolors'
previous-version npm gitHead has the already investigated official 1.1.1 release
corroboration. Other source manifests matched exact name/version/licence. None
proves a source-to-registry build. Known reviewed repository moves remain
jridgewell/sourcemaps and made-in-common/magic-string; future drift is not allowed.

| Package | Exact version | Published UTC | Licence | Immutable upstream manifest |
| --- | --- | --- | --- | --- |
| `@babel/helper-string-parser` | 7.29.11 | 2026-10-23T22:45:03.879000+00:00 | MIT | [source](https://github.com/babel/babel/blob/d4e8b0f35f6d100138ad545ecc5bd6876cc91d1f/packages/babel-helper-string-parser/package.json) |
| `@babel/helper-validator-identifier` | 7.29.7 | 2026-05-25T11:15:31.539000+00:00 | MIT | [source](https://github.com/babel/babel/blob/4fba7541180bf5f58256d8e358b544e3831ad090/packages/babel-helper-validator-identifier/package.json) |
| `@babel/parser` | 7.29.12 | 2026-10-29T16:43:44.930000+00:00 | MIT | [source](https://github.com/babel/babel/blob/b3e65f9560419bf3f5ae49b29d7001a8ab8ab71e/packages/babel-parser/package.json) |
| `@babel/types` | 7.29.11 | 2026-10-23T22:45:13.368000+00:00 | MIT | [source](https://github.com/babel/babel/blob/d4e8b0f35f6d100138ad545ecc5bd6876cc91d1f/packages/babel-types/package.json) |
| `@jridgewell/sourcemap-codec` | 1.5.5 | 2025-08-12T06:43:59.139000+00:00 | MIT | [source](https://github.com/jridgewell/sourcemaps/blob/095a5825c482003597a30aa380b50159219f3618/packages/sourcemap-codec/package.json) |
| `@volar/language-core` | 2.4.33 | 2026-12-06T18:57:10.986000+00:00 | MIT | [source](https://github.com/volarjs/volar.js/blob/925c2143e05f9da108907c2a67ff245235210a62/packages/language-core/package.json) |
| `@volar/language-service` | 2.4.33 | 2026-12-06T18:58:50.787000+00:00 | MIT | [source](https://github.com/volarjs/volar.js/blob/925c2143e05f9da108907c2a67ff245235210a62/packages/language-service/package.json) |
| `@volar/source-map` | 2.4.33 | 2026-12-06T18:56:46.670000+00:00 | MIT | [source](https://github.com/volarjs/volar.js/blob/925c2143e05f9da108907c2a67ff245235210a62/packages/source-map/package.json) |
| `@volar/typescript` | 2.4.33 | 2026-12-06T19:01:00.351000+00:00 | MIT | [source](https://github.com/volarjs/volar.js/blob/925c2143e05f9da108907c2a67ff245235210a62/packages/typescript/package.json) |
| `@vue/compiler-core` | 3.5.47 | 2026-12-03T07:10:28.192000+00:00 | MIT | [source](https://github.com/vuejs/core/blob/4d464dc86a2861b6bc2aff36c3a5850ccb2d3f7c/packages/compiler-core/package.json) |
| `@vue/compiler-dom` | 3.5.47 | 2026-12-03T07:09:11.728000+00:00 | MIT | [source](https://github.com/vuejs/core/blob/4d464dc86a2861b6bc2aff36c3a5850ccb2d3f7c/packages/compiler-dom/package.json) |
| `@vue/compiler-sfc` | 3.5.47 | 2026-12-03T07:10:07.977000+00:00 | MIT | [source](https://github.com/vuejs/core/blob/4d464dc86a2861b6bc2aff36c3a5850ccb2d3f7c/packages/compiler-sfc/package.json) |
| `@vue/compiler-ssr` | 3.5.47 | 2026-12-03T07:09:22.796000+00:00 | MIT | [source](https://github.com/vuejs/core/blob/4d464dc86a2861b6bc2aff36c3a5850ccb2d3f7c/packages/compiler-ssr/package.json) |
| `@vue/language-core` | 3.4.1 | 2026-12-07T00:49:47.548000+00:00 | MIT | [source](https://github.com/vuejs/language-tools/blob/8ddc6b89494286afa7832f6da334cb1f6db065ef/packages/language-core/package.json) |
| `@vue/reactivity` | 3.5.47 | 2026-12-03T07:10:50.165000+00:00 | MIT | [source](https://github.com/vuejs/core/blob/4d464dc86a2861b6bc2aff36c3a5850ccb2d3f7c/packages/reactivity/package.json) |
| `@vue/runtime-core` | 3.5.47 | 2026-12-03T07:10:54.279000+00:00 | MIT | [source](https://github.com/vuejs/core/blob/4d464dc86a2861b6bc2aff36c3a5850ccb2d3f7c/packages/runtime-core/package.json) |
| `@vue/runtime-dom` | 3.5.47 | 2026-12-03T07:13:31.615000+00:00 | MIT | [source](https://github.com/vuejs/core/blob/4d464dc86a2861b6bc2aff36c3a5850ccb2d3f7c/packages/runtime-dom/package.json) |
| `@vue/server-renderer` | 3.5.47 | 2026-12-03T07:11:04.446000+00:00 | MIT | [source](https://github.com/vuejs/core/blob/4d464dc86a2861b6bc2aff36c3a5850ccb2d3f7c/packages/server-renderer/package.json) |
| `@vue/shared` | 3.5.47 | 2026-12-03T07:09:47.238000+00:00 | MIT | [source](https://github.com/vuejs/core/blob/4d464dc86a2861b6bc2aff36c3a5850ccb2d3f7c/packages/shared/package.json) |
| `alien-signals` | 3.2.1 | 2026-05-14T14:29:07.122000+00:00 | MIT | [source](https://github.com/stackblitz/alien-signals/blob/8734d386d925025d0e99419bd9161c17b112c5ee/package.json) |
| `csstype` | 3.2.4 | 2026-11-17T09:43:05.615000+00:00 | MIT | [source](https://github.com/frenic/csstype/blob/594e26b6207be911d960020584cc0bbc28e2e464/package.json) |
| `entities` | 7.0.1 | 2026-01-21T13:46:30.165000+00:00 | BSD-2-Clause | [source](https://github.com/fb55/entities/blob/994259f32eba1c822c16da075656f745c493c560/package.json) |
| `estree-walker` | 2.0.2 | 2020-12-08T17:07:42.670000+00:00 | MIT | [source](https://github.com/Rich-Harris/estree-walker/blob/3ac96d685ddedb1701009945d9911fa41d60b0ce/package.json) |
| `magic-string` | 0.30.21 | 2025-10-24T00:59:47.122000+00:00 | MIT | [source](https://github.com/made-in-common/magic-string/blob/410fd4d080d8bf0b5be900c16c8ba11276fd8749/package.json) |
| `muggle-string` | 0.4.1 | 2023-12-06T03:29:14.162000+00:00 | MIT | [source](https://github.com/johnsoncodehk/muggle-string/blob/2953aa8b6cc15cd024b3bfe4c1749dbf56b1e2f9/package.json) |
| `nanoid` | 3.3.20 | 2026-10-05T09:44:40.679000+00:00 | MIT | [source](https://github.com/ai/nanoid/blob/d76f633e0201c1299d735a6544c4c4a05c882f0b/package.json) |
| `path-browserify` | 1.0.1 | 2020-03-03T16:52:38.480000+00:00 | MIT | [source](https://github.com/browserify/path-browserify/blob/872fec31a8bac7b9b43be0e54ef3037e0202c5fb/package.json) |
| `picocolors` | 1.1.1 | 2024-10-16T18:20:03.921000+00:00 | ISC | [source](https://github.com/alexeyraspopov/picocolors/blob/7249f8c5d4825550f70bc1ea98652639933d3bbd/package.json) |
| `picomatch` | 4.0.4 | 2026-03-23T20:39:47.960000+00:00 | MIT | [source](https://github.com/micromatch/picomatch/blob/e5474fc1a4d7991870058170407dda8a42be5334/package.json) |
| `postcss` | 8.5.32 | 2026-10-26T20:36:42.832000+00:00 | MIT | [source](https://github.com/postcss/postcss/blob/2455ac8212fe66bc3248aa01186a52c27c87da5a/package.json) |
| `source-map-js` | 1.3.0 | 2026-11-29T22:53:22.256000+00:00 | BSD-3-Clause | [source](https://github.com/7rulnik/source-map-js/blob/5fef0c21dba03277e97d5bf22fc9e18d77342c5b/package.json) |
| `typescript` | 6.0.3 | 2026-04-16T23:38:27.905000+00:00 | Apache-2.0 | [source](https://github.com/microsoft/TypeScript/blob/050880ce59e30b356b686bd3144efe24f875ebc8/package.json) |
| `vscode-jsonrpc` | 8.2.0 | 2023-09-19T12:32:06.066000+00:00 | MIT | [source](https://github.com/microsoft/vscode-languageserver-node/blob/a705ba5e4d32b1583ac7f2daa8c71652d8bf1f93/jsonrpc/package.json) |
| `vscode-languageserver-protocol` | 3.17.5 | 2023-09-26T10:50:33.995000+00:00 | MIT | [source](https://github.com/microsoft/vscode-languageserver-node/blob/4f782ceac1b4444d335a32561bda0ded305c401e/protocol/package.json) |
| `vscode-languageserver-textdocument` | 1.0.11 | 2023-09-26T09:28:27.180000+00:00 | MIT | [source](https://github.com/microsoft/vscode-languageserver-node/blob/4f782ceac1b4444d335a32561bda0ded305c401e/textDocument/package.json) |
| `vscode-languageserver-types` | 3.17.5 | 2023-09-26T10:23:06.690000+00:00 | MIT | [source](https://github.com/microsoft/vscode-languageserver-node/blob/4f782ceac1b4444d335a32561bda0ded305c401e/types/package.json) |
| `vscode-uri` | 3.0.8 | 2023-10-05T09:39:42.462000+00:00 | MIT | [source](https://github.com/microsoft/vscode-uri/blob/53e4ca6263f2e4ddc35f5360c62bc1b1d30f27dd/package.json) |
| `vue` | 3.5.47 | 2026-12-03T07:11:49.610000+00:00 | MIT | [source](https://github.com/vuejs/core/blob/4d464dc86a2861b6bc2aff36c3a5850ccb2d3f7c/packages/vue/package.json) |
| `vue-tsc` | 3.4.1 | 2026-12-07T00:49:08.171000+00:00 | MIT | [source](https://github.com/vuejs/language-tools/blob/8ddc6b89494286afa7832f6da334cb1f6db065ef/packages/tsc/package.json) |

No artifact download, package manager/resolver, package code, hook or bin was run
for this candidate. This PR changes only proposal/review data. CI validates
publishable bytes and the existing admitted toolchains; it does not install this
39-package candidate. No active manifest, allowlist, scanner rule, resource,
deployment, data/migration or paid service is introduced.
