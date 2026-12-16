# Install a reviewed locked graph

Use this path when a task needs npm/Cargo dependencies. First follow the
[dependency policy](dependency-policy.md) and verify project identity. Real
package changes remain blocked while [#21](https://github.com/levibroeksma/dungeon-mastery/issues/21)
awaits end-test review. Synthetic disposable fixtures are allowed for that test.
This guide does not authorize installing a toolchain or creating a lockfile.

After owner acceptance of the gate, supply the reviewed **literal** SHA-256
values for the manifest and lockfile. Do not recalculate them automatically
inside an install command: that would silently approve a changed input binding.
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
technically revoked by repository scripts. During gate acceptance, CI bootstrap
checks also reject new persistent npm/Cargo setup; changing that check requires
an explicit reviewed diff. When real package setup is approved, wire its local
and CI commands through this same entry point before lifting the bootstrap block.
