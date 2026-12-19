# Review dependency changes and target evidence

When reviewing npm/Cargo changes, compare the intended fixed base/head commits:

```sh
python3 tooling/dependency_changes.py --project . \
  --base FULL_REVIEWED_BASE_COMMIT_SHA --head FULL_REVIEWED_HEAD_COMMIT_SHA
```

Placeholders fail. Use the actual PR base and head, including for a stacked PR.
The command examines committed bytes; it does not examine staged or working
changes. Commit the reviewed candidate before producing final PR evidence.
Read the JSON changes in the local output or CI's dependency-changes step log.
Review additions, removals, source/integrity, normal/peer edges, per-location
roles and manifest/lock hashes. Byte-only changes still invalidate prior input
bindings. Renames appear as removal/addition. Direct/transitive labels describe
incoming edges; one package can have both roles. A clean diff or unchanged lock
is not evidence of registry authenticity, safety or target compatibility.

Run the [security review](security-review.md) on intended publishable bytes.
Follow [guarded installation](locked-installation.md) using reviewed literal
hashes and fresh full proof. Do not pipe freshly calculated hashes from this
report into the installer. Existing local and CI installation fixtures test both
npm and Cargo; changed bytes or missing proof must fail before native execution.
This task adds no package, native execution permission or target installation.

## Worker build handoff to #18/#25

The current command returns N/A when apps/api has no Cargo manifest. Once one
exists, it fails until a concrete reviewed Worker build profile replaces that
blocker. A metadata-only graph or host build cannot satisfy the target criterion.
Before implementing that profile, record the exact Worker target, tool versions,
root/transitive packages, default/selected features and target-specific graph.
Extend unsupported parser semantics with tests and full gate evidence before
selecting real packages. Review build scripts, procedural macros and other code
execution separately from dependency-only materialization.

After fresh safe installation, run the reviewed build against that actual
already-provided target with frozen/offline/locked inputs, sanitized environment
and no unvalidated downloads. Propagate native build failures. Prove a working
fixture and an incompatible fixture, check source/lock/tool integrity around
execution and retain the actual target command/result. An unavailable target,
missing target graph or failed build must block; do not install a target silently,
substitute host success, override cfg or accept a saved compatibility boolean.
No target profile is authorized by this future handoff. See the
[specification](../specifications/target-lock-governance.md) for present limits.
