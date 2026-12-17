# Install a reviewed locked graph

Use this path when a task needs npm/Cargo dependencies. First follow the
[dependency policy](dependency-policy.md) and verify project identity. The #21
installation-path end test was owner-accepted in #64. Each real package change
still needs its own complete pre-install packet. This guide alone does not
authorize installing a toolchain or creating a lockfile.

After owner acceptance of the gate, supply the reviewed **literal** SHA-256
values for the manifest and lockfile. Do not recalculate them automatically
inside an install command: that would silently approve a changed input binding.
From the owned Git root, first run the [repository security review](security-review.md)
against intended staged/working bytes. Fix findings or missing evidence before
proceeding; a saved report is not approval. The generic materializer remains
dependency-only and cannot authorize later code execution.
Use a new output path with an existing parent directory:

```sh
python3 tooling/dependency_install.py npm \
  --project /path/to/reviewed-project --output /tmp/dm-npm-dependencies \
  --manifest-sha256 REVIEWED_MANIFEST_SHA256 --lock-sha256 REVIEWED_LOCK_SHA256

python3 tooling/dependency_install.py cargo \
  --project /path/to/reviewed-project --output /tmp/dm-cargo-dependencies \
  --manifest-sha256 REVIEWED_MANIFEST_SHA256 --lock-sha256 REVIEWED_LOCK_SHA256
```

The placeholder hashes fail validation. This profile currently supports Linux. npm/Cargo must already exist and satisfy
the toolchain policy. Cargo and rustc must resolve to physical toolchain binaries,
not rustup shims. The gate fetches current canonical metadata, verifies the entire
supported locked graph/age/source, then downloads and checks exact archive bytes.
Only after all checks pass does it start offline native materialization. Failed
proof leaves no result workspace. A previous report or warm cache is not a
fallback for unavailable evidence.

The output is a dependency-only workspace with the unchanged manifest/lockfile,
`node_modules` or checked `vendor` files and `dependency-evidence.json`. npm
scripts/bin links are disabled. The fixed npm mode explicitly includes root dev
dependencies and their runtime graph; installed packages' own publisher dev tools
are excluded from lock/registry/archive edge selection. Every selected version
still needs the full gate. See the [selection amendment](../specifications/e01-m04-02-npm-selection.md). Cargo fetch/metadata do not compile or run package
code. Do not treat this result as authorization to run lifecycle/build scripts,
procedural macros or application code. Unsupported graph/mode/archive semantics
stop; propose the missing behavior with tests before changing dependencies.

Local/CI validation uses preinstalled tools and no public package artifacts:

```sh
python3 -m unittest discover -s tooling/tests -v
python3 tooling/tests/test_dependency_install.py npm cargo
```

The second command requires **both** tools and fails if one is missing. For a
partial local diagnostic, pass only `npm` or `cargo` and disclose the missing
route; CI must run both. Fixtures generate packages, lockfiles and caches in
private temporary directories, call the production install function, and remove
them. They verify repeatability and nonexecution; negative tests in the first
command assert zero native subprocess calls. See the
[scoped specification](../specifications/e01-m04-02-install-paths.md) for exact
profile, limits and evidence requirements.

Direct `npm install`, `npm ci`, `cargo fetch`, `cargo build` or framework generators
outside this gate are not an approved installation path. Shell access cannot be
technically revoked by repository scripts. The structural bootstrap check admits only the hash-bound tool-only TypeScript
and Vue manifest pairs; it rejects other persistent npm/Cargo setup. The
[native TypeScript route](../contributing/native-typescript-checks.md) explicitly
uses this same fresh gate before compiler loading. Structural checks or a
materialization report never grant general package execution approval. Further
package setup needs its own reviewed diff and full local/CI gate integration.

The optional npm-only `--npm-runtime-caret` profile permits full stable carets in
installed runtime declarations, with exact root pins and already selected exact
locked versions. It does not resolve/select versions or enable unsupported
optional/peer/workspace/platform modes. Use the same explicit profile in the
[security review](security-review.md) first. Registry, lock and verified archive
raw declarations must agree; all age/source/graph/byte/offline safeguards remain.
The default is exact-only; Cargo rejects the npm-only flag. No real candidate or
package-code execution is approved by enabling this syntax profile.

For the fixed dependency-only Vue compiler graph, use the
[Vue toolchain entry point](../contributing/vue-compiler-toolchain.md). It repeats
whole-repository preflight and this full gate with reviewed literal bindings.
It grants no compiler loading/execution permission.

For a separately reviewed peer graph, the [peer integration](../specifications/npm-peer-installation.md)
adds `--npm-runtime-peers` together with `--npm-runtime-caret` in both security
review and npm materialization. Defaults still reject peers. The full route
correlates raw peer requirements and optional markers at every locked location,
fresh registry response and verified archive, and records the peer profile.
Absent optional peers are not selected; a supplied provider must materialize
exactly. Root peers and other unsupported modes remain blocked. Cargo install/
fetch reject npm-only options. A local graph or saved report is not permission.

Run `python3 tooling/tests/test_dependency_npm_peer_install.py` for the six actual
disposable offline CLI proofs; the same command runs in CI. Boundary discovery
adds negative registry/archive/profile/age/input/byte and security checks without
native package execution. This qualification approves no real Vue candidate.
