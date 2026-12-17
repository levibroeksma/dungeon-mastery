# Vue compiler candidate and installation evidence

This timed review supports the [materialization specification](../specifications/vue-compiler-materialization.md).
It is not a reusable approval, source-build attestation or compiler execution permit.
Standard Node/Python libraries cannot compile Vue SFCs; the selected Vue compiler
is the framework's own implementation. TypeScript supports its later script role.
The roots are tools only; no framework runtime or application is added.

## Metadata and source review before acquisition

The candidate was selected from canonical metadata without a resolver or package
manager. Complete closure: 18 exact packages, 27 edges, no omissions or orphans.
A fresh accepted registry-graph validation passed at 2026-12-17T08:02:53.509406Z.
Only root dev dependencies and their installed runtime closure are selected;
publisher dev tools, peer/optional/workspace/platform modes are not enabled.
Canonical artifact URLs and SHA512 values are retained in the literal lockfile.

- Manifest SHA256: `7bc2443642eef24afc17d723cef165dedc10ee9459cbe6839c2e2e348fd8df4d`.
- Lock SHA256: `fd0bc805322770792738a1c5c7918d55dbc29be3a90b9e1b36dfe777699cdd35`.
- All 54 exact-version GitHub advisory queries (reviewed, unreviewed, malware)
  completed without active findings at 07:59:25–07:59:53 UTC on 2026-12-17.
  No authentication/rate-limit fallback. This does not prove absence of risk.
- No selected lifecycle/install hooks, gypfile or optional/peer metadata.
  Babel parser, nanoid and TypeScript declare bins; neither link nor execute them.
- Every explicit Node engine admits the provided Node24. Missing engine fields
  are unspecified, not runtime compatibility proof. No package code is loaded.
- Licences: 14 MIT; ISC, BSD-2-Clause, BSD-3-Clause and Apache-2.0 once each.
  Preserve notices in the materialized packages.

The table records canonical npm retrieval/publication times and immutable
upstream manifests reviewed for name/version/licence. Each observed age was
calculated as exact elapsed UTC time and passed ≥48 hours before acquisition.
The full gate repeats fresh age/source/graph proof before every materialization.

| Package | Exact version | Published UTC | npm checked UTC | Licence / Node engine | Immutable source manifest |
| --- | --- | --- | --- | --- | --- |
| `@babel/helper-string-parser` | 7.29.11 | 2026-10-23T22:45:03.879000Z | 2026-12-17T07:57:23.314130Z | MIT / >=6.9.0 | [source](https://github.com/babel/babel/blob/d4e8b0f35f6d100138ad545ecc5bd6876cc91d1f/packages/babel-helper-string-parser/package.json) |
| `@babel/helper-validator-identifier` | 7.29.7 | 2026-05-25T11:15:31.539000Z | 2026-12-17T07:57:23.533860Z | MIT / >=6.9.0 | [source](https://github.com/babel/babel/blob/4fba7541180bf5f58256d8e358b544e3831ad090/packages/babel-helper-validator-identifier/package.json) |
| `@babel/parser` | 7.29.12 | 2026-10-29T16:43:44.930000Z | 2026-12-17T07:57:23.935183Z | MIT / >=6.0.0 | [source](https://github.com/babel/babel/blob/b3e65f9560419bf3f5ae49b29d7001a8ab8ab71e/packages/babel-parser/package.json) |
| `@babel/types` | 7.29.11 | 2026-10-23T22:45:13.368000Z | 2026-12-17T07:57:24.093525Z | MIT / >=6.9.0 | [source](https://github.com/babel/babel/blob/d4e8b0f35f6d100138ad545ecc5bd6876cc91d1f/packages/babel-types/package.json) |
| `@jridgewell/sourcemap-codec` | 1.5.5 | 2025-08-12T06:43:59.139000Z | 2026-12-17T07:57:24.283602Z | MIT / unspecified | [source](https://github.com/jridgewell/sourcemaps/blob/095a5825c482003597a30aa380b50159219f3618/packages/sourcemap-codec/package.json) |
| `@vue/compiler-core` | 3.5.47 | 2026-12-03T07:10:28.192000Z | 2026-12-17T07:57:24.586899Z | MIT / unspecified | [source](https://github.com/vuejs/core/blob/4d464dc86a2861b6bc2aff36c3a5850ccb2d3f7c/packages/compiler-core/package.json) |
| `@vue/compiler-dom` | 3.5.47 | 2026-12-03T07:09:11.728000Z | 2026-12-17T07:57:24.789159Z | MIT / unspecified | [source](https://github.com/vuejs/core/blob/4d464dc86a2861b6bc2aff36c3a5850ccb2d3f7c/packages/compiler-dom/package.json) |
| `@vue/compiler-sfc` | 3.5.47 | 2026-12-03T07:10:07.977000Z | 2026-12-17T07:57:24.982870Z | MIT / unspecified | [source](https://github.com/vuejs/core/blob/4d464dc86a2861b6bc2aff36c3a5850ccb2d3f7c/packages/compiler-sfc/package.json) |
| `@vue/compiler-ssr` | 3.5.47 | 2026-12-03T07:09:22.796000Z | 2026-12-17T07:57:25.144989Z | MIT / unspecified | [source](https://github.com/vuejs/core/blob/4d464dc86a2861b6bc2aff36c3a5850ccb2d3f7c/packages/compiler-ssr/package.json) |
| `@vue/shared` | 3.5.47 | 2026-12-03T07:09:47.238000Z | 2026-12-17T07:57:25.322731Z | MIT / unspecified | [source](https://github.com/vuejs/core/blob/4d464dc86a2861b6bc2aff36c3a5850ccb2d3f7c/packages/shared/package.json) |
| `entities` | 7.0.1 | 2026-01-21T13:46:30.165000Z | 2026-12-17T07:57:25.425036Z | BSD-2-Clause / >=0.12 | [source](https://github.com/fb55/entities/blob/994259f32eba1c822c16da075656f745c493c560/package.json) |
| `estree-walker` | 2.0.2 | 2020-12-08T17:07:42.670000Z | 2026-12-17T07:57:25.519721Z | MIT / unspecified | [source](https://github.com/Rich-Harris/estree-walker/blob/3ac96d685ddedb1701009945d9911fa41d60b0ce/package.json) |
| `magic-string` | 0.30.21 | 2025-10-24T00:59:47.122000Z | 2026-12-17T07:57:25.626428Z | MIT / unspecified | [source](https://github.com/made-in-common/magic-string/blob/410fd4d080d8bf0b5be900c16c8ba11276fd8749/package.json) |
| `nanoid` | 3.3.20 | 2026-10-05T09:44:40.679000Z | 2026-12-17T07:57:25.754539Z | MIT / ^10 || ^12 || ^13.7 || ^14 || >=15.0.1 | [source](https://github.com/ai/nanoid/blob/d76f633e0201c1299d735a6544c4c4a05c882f0b/package.json) |
| `picocolors` | 1.1.1 | 2024-10-16T18:20:03.921000Z | 2026-12-17T07:57:25.849994Z | ISC / unspecified | [source](https://github.com/alexeyraspopov/picocolors/blob/7249f8c5d4825550f70bc1ea98652639933d3bbd/package.json) |
| `postcss` | 8.5.32 | 2026-10-26T20:36:42.832000Z | 2026-12-17T07:57:25.988338Z | MIT / ^10 || ^12 || >=14 | [source](https://github.com/postcss/postcss/blob/2455ac8212fe66bc3248aa01186a52c27c87da5a/package.json) |
| `source-map-js` | 1.3.0 | 2026-11-29T22:53:22.256000Z | 2026-12-17T07:57:26.086239Z | BSD-3-Clause / >=6.0.0 | [source](https://github.com/7rulnik/source-map-js/blob/5fef0c21dba03277e97d5bf22fc9e18d77342c5b/package.json) |
| `typescript` | 6.0.3 | 2026-04-16T23:38:27.905000Z | 2026-12-17T07:57:26.836936Z | Apache-2.0 / >=14.17 | [source](https://github.com/microsoft/TypeScript/blob/050880ce59e30b356b686bd3144efe24f875ebc8/package.json) |

Source discrepancies were investigated before artifact acquisition:

- `@jridgewell/sourcemap-codec`: the [old official repository README](https://github.com/jridgewell/sourcemap-codec/blob/363fb9bea57909bd49748d522478bd42b20fd57e/README.md)
  points to `jridgewell/sourcemaps`; npm gitHead
  `095a5825c482003597a30aa380b50159219f3618` has the exact package/version/MIT.
- `magic-string`: GitHub canonicalizes the old Rich-Harris slug to
  `made-in-common/magic-string`, repository ID 26143240. The immutable release
  manifest above matches name/version/MIT. This does not approve future drift.
- `picocolors`: npm gitHead `6f0a4638348ed20633d623ee973f9c9a96f65104`
  still declares 1.1.0. The official v1.1.1 commit in the table is one commit
  ahead; only CHANGELOG.md/package.json changed. That explains the source-version
  discrepancy. Registry bytes must still pass SRI/archive checks; no build
  attestation is claimed. Materialization does not load this code.
- Source-map-js's repository licence classifier is NOASSERTION; its exact package
  manifest and LICENSE contain BSD-3-Clause terms. Sourcemap-codec's monorepo
  classifier is null; its package manifest/LICENSE contain MIT terms.

Coordinator reviewed this packet at 2026-12-17T08:08:26.802730+00:00. No metadata blocker
remained for dependency-only materialization. Executable use remains a separate
scope. Unexpected source changes require review, not automatic trust.

## Actual installation and review results

Local production CLI proof passed twice on 2026-12-17. Both calls used a new
workspace, fresh whole-repository preflight, fresh complete metadata, all archive
SRI/declaration checks and offline npm 11.19.1 with scripts/bin-links disabled.
Neither call loaded the installed compiler or another selected package.


- Run 1: preflight 2026-12-17T08:15:30.313627+00:00, 155 files, 18 distinct packages, zero findings; fresh package metadata 2026-12-17T08:15:30.378350+00:00–2026-12-17T08:15:32.057617+00:00.
- Run 2: preflight 2026-12-17T08:16:15.045470+00:00, 155 files, 18 distinct packages, zero findings; fresh package metadata 2026-12-17T08:16:15.112305+00:00–2026-12-17T08:16:16.735542+00:00.

All 651 result files matched, including manifest/lock and all
installed payload bytes. Only the root timestamp-bearing install report was
excluded from byte equality; each report independently matched all 18 selected
versions and the dependency-only/caret profiles. Original inputs stayed bound.
Payload-inventory SHA256: `93a0997f7e025b3a5a59cf521b40f930f958b90d59bc9e76749cf88505e26cdd`.
Gate SHA256: `c84eb2a9e1ffb7459d474be387a85f6d7d76542cefb3901c5d64212dfe943a63`.

| Package | Version | Verified archive SHA256 (both runs) |
| --- | --- | --- |
| `@babel/helper-string-parser` | 7.29.11 | `b5981604e0bed54da225c594dcf50bc3dd97ef2c5749361f4d01c3608bc50f46` |
| `@babel/helper-validator-identifier` | 7.29.7 | `7a31904bc45f1bb232d5e5dd797d12296f4a27fb4bf0f6d517827700f997dc1f` |
| `@babel/parser` | 7.29.12 | `4f84186c5cff1f7fe6909f6daa81fe17848526eab62ea0e21b7c9864ccbe8193` |
| `@babel/types` | 7.29.11 | `8b5f60bb490c0f306e9c01a51e1603442d04c666bb500e087e70dcfb1fbb0296` |
| `@jridgewell/sourcemap-codec` | 1.5.5 | `47ad3b0d20a2e5e31ed65049829440fb1e3d4ac554d93f8040562c1821816585` |
| `@vue/compiler-core` | 3.5.47 | `a9787fa0d668a44bbcaaaf7f30eacdaae876becca455575d1f45196390b857c0` |
| `@vue/compiler-dom` | 3.5.47 | `a71f9eccad50954888273f65d7d693c8a9c46208674f30374354d9682ea82cd4` |
| `@vue/compiler-sfc` | 3.5.47 | `53e8471c896984185d1229f63c964601cc5734bfd86e2ee1f5a042f4667963f7` |
| `@vue/compiler-ssr` | 3.5.47 | `12dbc5f161a59a47be70ccff800f085406608a0b66d064ff97f8345d3f9c5bdb` |
| `@vue/shared` | 3.5.47 | `c930016f345a2a2c7ab157431fcacb5f12e5ab970ff94ba490fde89853f5c2f9` |
| `entities` | 7.0.1 | `554b7e2a79fa9eda0439714011fa42d77c6829842faa91e022070015bfd483a0` |
| `estree-walker` | 2.0.2 | `302931e539a9c5568d56634119290c4df9a7bde64a2f2dbc646d6013e3b03c58` |
| `magic-string` | 0.30.21 | `fa49762567dca44e8ccf327f365d250e04c482bf7a4ed0ae7d03659b09ac656f` |
| `nanoid` | 3.3.20 | `5ae134779aa22c2c04b691d361bc1f3c004c354e81c7ee166ea1c6e848eedc4f` |
| `picocolors` | 1.1.1 | `d3aedb2807967b7eb37fd11b03b7e3701e725af79c650d0812ff7213f8f882d9` |
| `postcss` | 8.5.32 | `8e8eb3453860bfc35cd0e51653a3565980a2d83e4ddcf93f8fa5455754cf9066` |
| `source-map-js` | 1.3.0 | `93b42c8ee33df072842141fa9218dbf264646db91290fba0cec6b4401aeee08d` |
| `typescript` | 6.0.3 | `33cd0ee1beaa8c9e9d15a9da836c62ddea4c34a42d7c2d349dbc80d94165d22a` |

Validation: `python3 -m unittest discover -s tooling/tests -v` passed 232 tests;
`sh tooling/verify-bootstrap.sh` passed with precisely the four fixed paths.
The new boundary suite first failed because the proposed Vue entry point did
not exist, then passed all five tests. Changed bindings, valid linked inputs and
missing fresh security/install proof reject; each call repeats the full route.
Existing graph/archive/age/changed-input/bad-byte negatives remain passing.

Independent read-only review found two proof gaps: use actual CLI dispatch in
the repeat proof, and use valid matching symlink targets. Both were fixed and
re-reviewed; no remaining review blocker. TS's original compiler hashes and its
exact install mode are preserved. A fresh-context agent read the relevant
instructions and correctly rejected prior-report/installed-output reuse during
an advisory outage, selected repository-wide caret preflight plus exact TS
installation, and found no supported SFC typechecking command. This is one
synthetic scenario, not loader enforcement or a general compliance claim.

Local Cargo is absent; the existing real Rust/Cargo and complete TS suites run
in CI. CI and owner review/merge are pending at this source snapshot; the PR
records actual immutable runs and readiness. No full Vue or #15 acceptance.
