# Materialize the reviewed Vue compiler toolchain

This is the dependency-only prerequisite for the Vue portion of
[#15](https://github.com/levibroeksma/dungeon-mastery/issues/15).
Read the [specification](../specifications/vue-compiler-materialization.md) for
the fixed candidate graph and review evidence. It does not check Vue sources.

With existing Python, Git and physical Linux npm, run from the owned Git root:

```sh
python3 tooling/verify-identity.py
# Review and stage intended tracked changes before the whole-repository scan.
python3 tooling/vue_toolchain.py --output /path/to/new-private-workspace
```

Use a new output path with an existing private parent directory. The command
fixes the tool-only manifest/lock bindings and requirement profile internally.
It checks the complete publishable repository and all selected packages with
the [security preflight](../supply-chain/security-review.md), then repeats the
[full install gate](../supply-chain/locked-installation.md). It checks fresh
canonical metadata, source, age ≥48h, complete edges and matching archive bytes
before script-free offline npm. Missing proof stops the operation. Neither a
previous JSON report nor an installed workspace replaces this fresh review.

The result contains the unchanged inputs, verified `node_modules` and install
evidence. Hooks and bin links are disabled. The CLI prints both current security
and installation evidence. It does not load a compiler, invoke bins or permit
package scripts, plugins, styles, user code or application execution. Keep the
output outside the repository. No application package setup is introduced.
If inputs change after native publication, the final binding check can reject
while leaving a dependency-only output. Treat that failed run as unusable; an
output directory's existence is not success or permission to load packages.

Local and CI use the same repeated materialization proof:

```sh
python3 -m unittest discover -s tooling/tests -p 'test_vue_toolchain.py' -v
python3 tooling/tests/test_vue_toolchain.py
```

The first command checks boundaries without acquiring packages. The second
materializes the 18-package fixed graph twice in disposable directories, repeats
fresh evidence checks, compares all installed bytes and bindings, and prints
reports plus a payload digest. Timestamp-bearing root install reports are
excluded from byte equality; each report must independently match the profile
and selected graph. No package code is loaded by the proof.

`python3 tooling/vue_toolchain.py --verify-toolchain` is an offline structural
binding check only. Bootstrap admits precisely the fixed TS and Vue manifest
pairs; it still rejects other persistent package setup. Whole-repository
preflight now explicitly supports installed stable-caret declarations in both
CLI routes and CI. The standalone TypeScript manifest and installation profile
remain exact, with their original literal bindings.

A later scoped PR must demonstrate the actual Vue/SFC checking routine, including
negative typing/tests and fresh package/source/execution evidence. Materialized
compiler bytes do not establish template typing or full #15 acceptance.

The current repository also has the separate
[39-package official Vue checking route](native-vue-checks.md). This document
retains the bounded 18-package dependency-only prerequisite; its historical
two-pair observations do not describe the complete current bootstrap inventory.
