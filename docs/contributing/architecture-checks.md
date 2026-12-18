# Check architecture and basic review signals

For #16, use the [specification](../specifications/architecture-checks.md) and
accepted [backend](../adr/0002-backend-boundaries.md) / [frontend](../adr/frontend-architecture.md)
boundaries. The same local and CI routine is:

```sh
python3 tooling/architecture.py --project .
```

Run from this checkout. It parses its own application inventory without executing application code. No initialized source is explicitly `not-applicable` with zero
analyzed files; a green fixture does not validate an absent application.

Frontend scripts use the admitted official TypeScript/Vue AST parsers through a
fresh complete toolchain/security gate. Every parser invocation binds the physical
Node, compiler payload, original/private driver and source JSON. Drift, missing
proof, expiry or a malformed/incomplete output inventory terminates the invocation.
An expected syntax/profile rejection is not an integrity failure or a permit.

The bounded frontend profile reads regular `.ts`/`.vue` files in `apps/web/src`.
Static imports/re-exports/type imports and single/double-quoted literal dynamic
imports create edges. Relative imports resolve only inventoried `.ts`, `.vue` or
`index.ts` candidates; `.js` maps to `.ts`. Missing/ambiguous targets, aliases,
unknown externals, computed/template-literal imports, CommonJS, ambient modules
and source/type/lib reference directives block. `vue` is the existing admitted
external; this classification never approves installing packages. The parser
conservatively rejects identifiers `require`, `module` and `exports`, even as
local names. Unsupported source kinds stop rather than silently disappear.

Both Vue script blocks are inspected. External `src` on any SFC block and script
attributes outside lang/setup, including generic constraints, are unsupported.
Inline template/style/custom-block asset graphs are not analyzed or executed;
this is a script-module boundary check, not a complete bundle/runtime graph.

Own-domain imports and acyclic imports of another domain's exact root `index.ts`
are permitted. Design-system/shared code cannot import domain/composition code;
pages/layouts compose public domain APIs and generic code. Index exports still
need semantic review; an index file is not blanket approval of a domain API.

Backend checks inspect direct normal/dev/build/target Cargo declarations and
local crate cycles, without Cargo, a resolver or downloading dependencies.
Put `architecture-role.json` beside each real Cargo.toml:

```json
{"role":"core","pure_external":[]}
```

Roles are `core`, `rules` or `outer`. Core cannot depend on outer/provider code;
rules cannot depend on core/outer/providers. Aliases retain actual package identity.
Pure externals require an explicit reviewed `pure_external` name; known provider
names remain forbidden even if listed. This is architecture classification, not
registry/version/age/feature/transitive or installation approval. Workspace and
inherited/patch/replace/feature semantics are unsupported in this initial direct
crate profile, including explicit package workspace membership. Legacy underscore
dependency tables reject. Extend with concrete tests when real setup needs them.
No Rust module/macros/indirect external dependency proof is claimed.

Rust source under crates/API is inventoried too. Orphan `.rs` files fail instead
of producing N/A. Raw physical/nonblank line and byte counts are observations,
not function/cyclomatic analysis. Normalized six-line windows signal duplicate
candidates, including comments; overlapping/boilerplate candidates can be benign.
Reports cap 100 groups and 16 occurrences per group. Build outputs in directories
`.git`, dist, node_modules and target are explicitly outside this source profile.

By default source is handwritten. To classify generated source or synthetic
fixtures, place `source-classification.json` in `apps/web/src`, or beside the
owning Cargo.toml. Map source-relative paths to reviewable reasons:

```json
{"generated":{"generated.ts":"linked generator/proof"},"fixtures":{}}
```

Only existing inventoried files can be classified. Classification labels metric
and duplicate observations; it cannot suppress import/crate/cycle enforcement.
Frontend duplicate candidates use exact AST-leaf sequences of 40 tokens, without
semantic equivalence claims. Basic frontend function/branch counts are AST
observations. No arbitrary LOC/complexity/duplication number fails this gate;
review determines whether a cohesive abstraction/refactor is appropriate.

Verify both levels:

```sh
python3 -m unittest discover -s tooling/tests -p 'test_architecture*.py' -v
python3 tooling/tests/test_architecture_frontend.py
```

The first uses dependency-free synthetic boundaries. The explicit command snapshots
one closed batch before a fresh gate, executes actual parsers and feeds real AST
records into boundary/cycle/duplicate rules. It does not reuse saved compiler
proof. Preserve root identity, source-age/bytes/security and owner-only merge
controls. No product modules, new packages, resource, deployment or service is added.
