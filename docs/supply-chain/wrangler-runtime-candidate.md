# Official Wrangler local-runtime candidate — source observations

Internal issue25/draft83, metadata and source review only. No npm lock/complete
transitive graph, artifact bytes, npm publication-time proof, installation or
execution approval is supplied here. Keep the dependency/security gates intact.
The official Rust Workers SDK plus Wrangler remains the selected stack; no
SDK-free bridge or remote Worker is substituted.

## Fresh candidate identities

Canonical read-only observations on2026-12-21T09:24–09:27Z found official
workers-sdk release `wrangler@4.176.0`, release ID487037172, non-draft and
non-prerelease, published2026-12-17T21:14:22Z. Its recorded target commit is
`c813f6802038f4d89d971f2dbeb2458b5db4f09f`. The exact npm record identifies
wrangler4.176.0 and the official cloudflare/workers-sdk repository directory
packages/wrangler. These correlate candidate identities, without proving that
the npm artifact was produced reproducibly from that commit.

The GitHub release is older than48hours at observation, but that date is **not**
substituted for the package version's own canonical npm publication timestamp.
The exact-version npm response contains neither `time` nor `_time`. The existing
full-packument reader rejected the root Wrangler record before body acquisition:
a follow-up GET-header observation at09:26:12.242973Z reported Content-Length
30099987bytes, exceeding its16MiB npm limit. The body was not read and the limit
was not raised. A separate HEAD lacked Content-Length. Before installing this
candidate, specify/test a bounded source profile that proves its actual npm
publication instant and all selected transitive timestamps; do not infer them
from versions, embedded operational names, Git dates or prior reports.

| Candidate | Canonical declaration observed |
| --- | --- |
| wrangler4.176.0 | Node>=22.19.0; bins wrangler/wrangler2/cf-wrangler;14 direct dependencies and optional fsevents2.3.3 |
| miniflare5.20261216.0 | Node>=22.19.0; includes workerd1.20261216.1, sharp0.35.5 and other runtime dependencies |
| workerd1.20261216.1 | Node>=16; bin/workerd; postinstall `node install.js`; five exact optional platform packages, including @cloudflare/workerd-linux-64 |
| esbuild0.28.2 | Node>=18; bin/esbuild; postinstall `node install.js`;26 exact optional platform packages, including @esbuild/linux-x64 |

Wrangler's direct npm versions are @cloudflare/kv-asset-handler0.5.1,
@cloudflare/unenv-preset2.16.2, @cloudflare/workers-types5.20261216.1,
@cloudflare/workers-utils0.67.0, @cspotcode/source-map-support0.8.1,
@types/yargs17.0.24, cloudflare5.2.0, devtools-protocol0.0.1182435,
esbuild0.28.2, miniflare5.20261216.0, path-to-regexp6.3.0, undici8.13.1,
unenv2.0.0-rc.24 and workerd1.20261216.1. This is **not** the transitive graph.
The provided CI Node24.22.3 meets the declared version threshold; that fact alone
does not qualify package/native-runtime compatibility or integrity.

The npm record's declared Wrangler archive is
https://registry.npmjs.org/wrangler/-/wrangler-4.176.0.tgz, with SRI
`sha512-dqkn9gfTwHyv5e+H2QgCWJu4/LmY4YSQWPJkAOXqbpinOWr5fknltH9xJt6/FidaV32DtgK7yR0J6dlMQFI0KQ==`.
It was not acquired or verified; a declared digest is metadata, not byte proof.

## Source-bound execution constraints

At the immutable workers-sdk commit, packages/wrangler/bin/wrangler.js checks
Node22.19.0 and spawns the same process.execPath with wrangler-dist/cli.js.
It forwards process.execArgv; a future execution profile must sanitize the parent
Node invocation and environment, not rely only on the package's version check.
The dev command describes a local server and the dev/args.ts source exposes
remote=false by default, local, ip, port and persist-to. No command was run.

The corresponding immutable installer sources are:

- workerd tagv1.20261216.1 resolves to commit
  `7eef6fae3a32acd7063619ef211bb18420e31c48`, npm/lib/node-install.ts.
- esbuild tagv0.28.2 resolves to commit
  `609683d892977362a0f99026cb74b96263d728a9`, lib/npm/node-install.ts.

Both scripts can attempt a nested npm install when a platform binary is absent,
then directly download its registry archive as a fallback. They also validate
binary versions through execution. Do not run these hooks unchanged, treat an
override/missing binary as harmless, or use npx to discover requirements. A later
profile needs exact source/graph/age/byte and execution-mode review, qualified
platform binaries, no unexpected downloads and negative missing/tampered-input
cases before invoking either wrapper. This note grants no hook disposition or
security exception. Miniflare's sharp dependency adds further native/platform
review; it is not covered by checking only workerd and esbuild.

A future local smoke must consume already validated Rust SDK/bindgen output,
use a private config without the template's cargo-install build command, bind
loopback on a verified free port, and keep all state private/disposable. Explicit
local mode, absent Cloudflare credentials, disabled telemetry and no remote
bindings/provisioning must be specified and verified from current source before
execution. Actual CLI options/config and positive/negative health behavior need
real Worker evidence; this is not a tested invocation or a hosted preview.

## Existing gate gaps and next proof

The installed-runtime-caret npm declaration reader currently rejects optional
requirements, and the installer rejects os/cpu/libc-dependent archives. This
candidate reaches both boundaries. Preserve those defaults; any necessary
new narrowly specified profile must prove selected Linux variants and excluded
variants, complete exact lock/source relationships, fresh>=48hour timestamps,
advisories, archive integrity and hooks/bins/native-child execution roles before
materialization. Source snippets and an empty advisory result alone do not
complete that gate. No package, script, executable or extra resource was created.

Sources: [official releases](https://api.github.com/repos/cloudflare/workers-sdk/releases?per_page=30),
[exact Wrangler metadata](https://registry.npmjs.org/wrangler/4.176.0),
[Miniflare metadata](https://registry.npmjs.org/miniflare/5.20261216.0),
[workerd metadata](https://registry.npmjs.org/workerd/1.20261216.1),
[esbuild metadata](https://registry.npmjs.org/esbuild/0.28.2),
[Wrangler launcher](https://github.com/cloudflare/workers-sdk/blob/c813f6802038f4d89d971f2dbeb2458b5db4f09f/packages/wrangler/bin/wrangler.js),
[dev arguments](https://github.com/cloudflare/workers-sdk/blob/c813f6802038f4d89d971f2dbeb2458b5db4f09f/packages/wrangler/src/dev/args.ts),
[workerd installer](https://github.com/cloudflare/workerd/blob/7eef6fae3a32acd7063619ef211bb18420e31c48/npm/lib/node-install.ts),
[esbuild installer](https://github.com/evanw/esbuild/blob/609683d892977362a0f99026cb74b96263d728a9/lib/npm/node-install.ts).
