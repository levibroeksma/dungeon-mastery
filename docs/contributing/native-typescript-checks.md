# Check standalone TypeScript sources

Use this supported portion of [#15](https://github.com/levibroeksma/dungeon-mastery/issues/15)
for reviewed first-party `.ts` files. Read the
[profile specification](../specifications/e01-m03-01-typescript-checks.md) for
compiler evidence and limits. Use the separate [Vue SFC routine](native-vue-checks.md) for official Vue checking; application setup remains outside this route.

First review/stage intended tracked repository changes. The
[security preflight](../supply-chain/security-review.md) rejects index/working-tree
drift, known secret shapes, active advisories and unreviewed install capabilities.
The TS CLI and explicit fixture batch run that same fresh preflight before any
compiler installation/loading. Existing GH_TOKEN authenticates metadata only;
package/compiler subprocesses receive their existing clean environment.
The repository-wide preflight explicitly supports the Vue toolchain's runtime
carets; this compiler's own bindings and install profile remain exact-only.

With preinstalled physical Linux Node >=20 and npm:

```sh
python3 tooling/native_typescript.py --project /path/to/reviewed-typescript
```

The source directory contains only regular UTF-8 `.ts` files/directories and at
least one `.test.ts`; it has no package manifest, config, assets or source links.
Static imports/exports within the snapshot use relative Node16-compatible `.js`
paths. External/ambient modules, source reference directives, CommonJS require
and dynamic imports are unsupported. Tests can use
plain top-level assertions that throw on failure; no test-framework dependency
is needed. No application or domain fixture is added to the repository.

The command verifies the reviewed compiler manifest/lock bindings, then runs the
existing full dependency gate with fresh registry evidence. Only matching bytes
are materialized through offline npm, with scripts and bin-links disabled. It
then loads the verified TypeScript 6.0.3 compiler explicitly. Do not run npm ci,
npx, global tsc, package scripts or a setup/downloader as a substitute. Missing
registry evidence/tools block; prior reports/caches do not grant approval.

Checks run on a private snapshot with a private HOME and clean environment:

1. Public compiler formatting API: two spaces, LF and semicolons, check-only.
2. Strict ES2022/Node16 type checking, no implicit ambient package types.
3. Compiler unused/return/fallthrough flags; AST rules reject explicit any,
   casts, non-null assertions and suppression comments.
4. Emit checked sources privately and run explicit `.test.js` files through
   Node's built-in `--test` runner. Require at least one test source.

A failure returns nonzero and names the stage. Native output is withheld because
diagnostics/test code can contain sensitive data. Use a synthetic reproduction
when debugging. Success reports exact input/driver/tool hashes, observed Node
version, compiler artifact/metadata evidence and completed stages. Source/tool
changes require a new check. This is not a general formatter/linter replacement,
Vue check, inferred-any proof or sandbox for untrusted tests.

Run the evidence:

```sh
python3 -m unittest discover -s tooling/tests -p 'test_native_typescript.py' -v
python3 tooling/tests/test_native_typescript.py
```

The first command needs no compiler install. The second repeatedly runs the
real fresh-gated route: two unchanged positive fixtures, formatting/type/lint/
assertion/suppression/runtime failures and unchanged-original checks. The same
commands run in CI. A Python-only pass is insufficient. Full #15 remains open
until all scoped acceptance criteria have actual evidence and owner acceptance.
