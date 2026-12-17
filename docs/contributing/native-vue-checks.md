# Check reviewed Vue SFC sources

Use this route for the bounded Vue portion of
[#15](https://github.com/levibroeksma/dungeon-mastery/issues/15). Read the
[specification](../specifications/native-vue-checks.md) for authorization,
acceptance criteria and evidence requirements. This command checks sources;
it does not scaffold or execute a Vue application.

Review and stage intended tracked repository changes before checking. Each
public invocation starts with the fixed toolchain's full fresh security and
installation gate. A previous report or cached package directory is not a
permit. Missing evidence, changed inputs or expired approval block the command.
Use preinstalled physical Linux Node >=20 and npm. Do not substitute npx,
global vue-tsc, package scripts or a package-manager downloader.

```sh
python3 tooling/native_vue.py --project /path/to/reviewed-vue-sources
```

The reviewed source directory contains regular UTF-8 `.vue` and `.ts` files,
at least one Vue SFC and at least one `logic/*.test.ts`. Source names use letters,
digits, underscores, dots, slashes and hyphens; hidden path components are
unsupported. Keep package manifests, tsconfig files, assets, generated files,
declarations and symbolic links outside this source input.

An SFC has a template and one `<script setup lang="ts">` block. Normal scripts,
styles, custom blocks, external sources, custom directives and extra block
attributes are unsupported. A `v-for` value/key/index alias must be a plain
identifier; destructuring, annotations and default values are unsupported. Imports name `vue` or reviewed relative files;
relative `.js` imports resolve to the matching `.ts` file. Dynamic imports,
CommonJS requires, external type modules and source-reference directives block.

The separate `logic/` subtree contains only dependency-free TypeScript and its
`.test.ts` sources. It cannot import Vue or application files. Only this subtree
executes native tests. Use plain assertions that throw on failure; no test
framework is installed. The command is for reviewed first-party sources and is
not a sandbox for untrusted code.

The command snapshots the sources privately and runs these stages:

1. Check LF, final newline and basic SFC whitespace. Check script formatting
   through the verified public TypeScript formatter: two spaces and semicolons.
2. Inspect script and parsed template expressions with AST rules. Reject explicit
   `any`, casts, non-null assertions and suppression comments. Reject template
   `$any`, `@vue-generic` comments and unsupported directives, including `v-pre` and `@vue-generic`. Root SFC comments that start a line
   with `@` are unsupported: the official compiler can treat them as configuration.
   A `v-for` alias must be a simple identifier; destructuring, type annotations
   and default expressions in aliases are unsupported.
3. Run the official verified `vue-tsc` API with strict TypeScript and
   `strictTemplates`. Use a private fixed configuration without plugins or ambient
   package types. Check script, template members, component props and events.
4. Use the existing [native TypeScript routine](native-typescript-checks.md) to
   format, type-check, lint and run the separate pure logic tests.

Display text is not parsed as a TypeScript expression. Ordinary text containing
“as”, “satisfies” or “v-pre” is allowed. Basic SFC whitespace is not a complete
Vue template formatter. These bounded AST rules do not prove absence of inferred
`any` or provide general application test coverage.

Source snapshots, compiler payload, private configuration, driver and physical
Node identity must stay unchanged across stages, including failed stages.
The real UTC approval window is checked before and after materialization, every
compiler/logic stage and every batch case. Expiry or clock rollback ends the
invocation; a previously materialized compiler does not extend approval.
Subprocesses receive private HOME/TMPDIR and an allowlisted environment without
project credentials. Native diagnostics are withheld because source and test
output can contain sensitive data. Failure returns nonzero with a fixed stage;
use a synthetic reproduction to investigate it. Success reports input hashes,
compiler entry hashes, physical Node identity, fresh gate evidence and stages.

Run the two distinct verification levels:

```sh
python3 -m unittest discover -s tooling/tests -p 'test_native_vue.py' -v
python3 tooling/tests/test_native_vue.py
```

Discovery runs mocked boundary tests without acquiring a compiler. The explicit
command runs the actual compiler against a closed synthetic batch: unchanged
positive/repeat inputs plus script/template/prop/event type errors, lint and
format failures, template escapes and a failing pure logic test. It snapshots
every fixture before one fresh materialization and checks immutability between
cases. The public per-project route always starts a new materialization. Only a
completed native run proves the actual compiler scenarios; Python-only success
is insufficient.
