# Target compatibility and lockfile governance

Task: #22 / E01-M04-03. Status: specification and investigation started;
implementation and acceptance remain pending. One complete task PR is intended.
Direct predecessor: draft PR #81, branch feat/e01-architecture-checks, head
f8f8b579d6e96f05d23ecb48713a4bd995555bd5. Its actual full CI50224676591
passed on2026-12-18T04:35:49Z. Root base main216d2b4; #80/#81 are not human-merged.
Any resulting child remains draft until dependency, retarget, diff, freshness
and new actual CI requirements are satisfied. Never merge into a temporary base.

## Sources and intended outcome

Use live #22, accepted backend boundaries, approved scope notes and canonical
supply-chain/locked-installation policy. M04-02 (#21) and backend design (#4) are
accepted prerequisites; their bounded evidence does not establish an actual
Worker build. Preserve the current complete source/age/graph/SRI/archive/result
checks and exact owner-approved disabled-hook scope/expiry.

Make direct and transitive dependency changes visible from immutable base/head
lock inventories. Reuse existing parsers and literal toolchain bindings; do not
resolve or install packages to produce a diff. Show package/source/integrity,
location and manifest/lock changes. Unknown schemas or incomplete pairs fail.
Unintended drift must stop before installation/execution, with a real negative
fixture rather than merely a post-install notice.

Separate target metadata review from actual build proof. There are currently
no Worker dependencies or initialized application Cargo manifests. Report that
absence as not applicable; host-tooling npm graphs are not Worker/WASM proof.
Do not invent target compatibility from a package name, a docs.rs host build,
a target label, a saved report or a host-only compiler success.

Before selecting real Worker packages, establish exact graph/features/source
and relevant target assumptions within the gate's supported profile. Stop on
unexamined Cargo workspace/features/targets instead of broadening admission.
After safe installation, the actual target must be built by the M03-04/M05-02
proof; #22 explicitly places WASM build evidence in that later task. Never
substitute cfg overrides or fabricated success for an unavailable target/tool.
A precise metadata/build handoff is needed; design it from existing code and
actual target capability, not a general approval database or resolver framework.

## Observable criteria and next step

- An unchanged validated lock remains byte-bound and reproducible.
- Modified lock/input/source/integrity without renewed proof stops before native
  installation; direct and transitive change records remain reviewable.
- Unsupported/missing target evidence blocks the affected Worker path; metadata
  observations cannot claim a successful target build.
- Real incompatible build failures propagate when that build path exists; no
  tooling/package install may precede its complete pre-install proof.
- Local/CI use the same bounded commands with synthetic positive/negative cases,
  explicit unimplemented/target-unavailable limits and actual evidence.

Next: inspect current lock/registry/native-build APIs and CI-provided target
capability, define the smallest executable governance boundary, and run Red
before code. No Worker SDK/version, new package, target download, resource,
deployment or paid infrastructure is selected or authorized here.

## Implemented contract and verification

The parent history above describes the start of work. The owner subsequently
merged #80 and #81; #81 merged into main as
dfe819c41e7e114975b07c2653b223ad4613d592. This task now targets that main history.

`tooling/dependency_changes.py` compares full immutable commit object IDs.
It reads bounded regular Git blobs without checkout, filters, package managers,
registry requests or resolution. Every discovered npm/Cargo pair on both sides
must be complete and pass the existing declared graph parser. Unsupported tree
entries, revisions, formats and graph selections stop with nonzero exit.
The report includes input SHA-256 values, package identities, locations,
canonical source/integrity declarations, normal/peer edges and direct/transitive
roles on each side. Package additions/removals, changed bindings and pure byte
drift remain visible. These are declarations, not authenticated registry facts.
The npm parser uses the existing stable-runtime-caret-peers profile; root pins
remain exact. Cargo retains its exact-only, no features/target selection profile.
Legacy dependency table aliases and package workspace selection now reject in
the shared lock reader rather than disappearing from the examined graph.

CI runs this command on the event's fixed base/head SHAs before any package
acquisition or native checks. Its JSON remains in the Actions step log. On
scheduled/manual runs base=head, which checks current graph structure without
claiming a historical PR diff. Local use runs the same command; resolve and
review the intended commits first. The report does not automatically approve
changed literal installation hashes. Existing full registry/48-hour/graph/byte
checks and literal toolchain bindings remain mandatory, including on unchanged
lockfiles. Existing disposable native install tests prove unchanged bytes,
reproducibility and rejection of drift/missing evidence/corrupt archives.

A Cargo manifest under apps/api causes an explicit Worker-build-profile blocker
and CLI failure. Its absence is N/A, never a successful Worker build. There is
no approved target-feature profile yet. No target, SDK, feature resolver or
execution authorization is invented by this task. The actual Worker build
criterion remains unproven until the later #18/#25 evidence explicitly requested
by #22 exists. This PR supplies the current governance boundary and handoff;
it must not close that remaining criterion as tested or claim Epic completion.

Regression sequence: five initial tests failed (three Cargo-selection assertions
and four missing diff API errors across five methods); implementation passed.
A sixth test exercises a real disposable Git repository: committed graph addition,
uncommitted corruption ignored, symbolic/invalid revisions rejected, committed
symlink rejected. Full boundary discovery passed 358 tests before adding that
sixth case; final counts and actual CI belong in the PR evidence.
