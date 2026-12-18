# Basic architecture and duplication checks

Task: #16 / E01-M03-02. Status: implemented and locally verified; dependent draft for owner review.
Parent: PR #80, branch feat/e01-native-vue-checks, head
567787fb50e4c51e703baa98cca9ccd3e36ef3e0; root base main216d2b4.
Its full initial CI50185344075 passed at2026-12-17T23:47:55Z. Owner merge is
pending. This task cannot become merge-ready before parent human acceptance.

## Sources and bounded outcome

Use the live #16 criteria, accepted backend/frontend boundary ADRs, coding
standards and approved scope notes. Implement one local/CI command with positive
and negative first-party fixtures. Do not create application crates/components,
new packages, advanced thresholds, a metric dashboard or arbitrary LOC limits.
Keep all implementation phases in this one task PR.

Enforce actual static frontend import boundaries and cycles where source exists.
Use already admitted official TypeScript/Vue parsers through the same fresh
fixed toolchain gate; never execute application code or parse with regexes that
claim complete TypeScript semantics. Relative source imports/re-exports and
literal dynamic imports form edges; unsupported resolution/computed imports
block explicitly. Resolve only inventoried regular source files. Domain-public
interfaces remain subject to semantic review; an index file does not authorize
exporting every implementation.

For backend manifests, inspect declared local Cargo crate dependencies and
cycles without invoking a resolver or downloading packages. Pure core/rules
cannot depend on Worker/transport/provider crates; aliases and supported
normal/dev/build/target declarations must retain package identity. Reject
unsupported workspace/source semantics rather than claim coverage. Rust's
intra-crate module visibility/macros and indirect external dependency behavior
still need native checks and semantic review; no full Rust AST proof is claimed.

Report basic nonblocking complexity observations and duplicate candidates.
Rust source has raw byte/physical/nonblank-line observations and normalized
six-line candidates, with no function/cyclomatic or Rust AST claim. Orphan
Rust source fails; explicit role/classification files remain co-located.
Keep handwritten source, explicitly inventoried generated source and fixtures
separate in reports. Classification cannot suppress import/cycle enforcement
for application source. Similar text is a review candidate, not proof that an
abstraction is appropriate. Do not fail merely on a metric/line-count threshold.

There is currently no initialized application source or Cargo manifest. Report
that state as not applicable, with zero analyzed application files; fixture
success is capability evidence and must not masquerade as app-code verification.

## Observable acceptance

- Valid boundary graph passes; forbidden provider/frontend-private import fails.
- A local dependency cycle fails; comments/literal text do not invent edges.
- Source outside inventory, links, ambiguous/computed/unsupported imports or
  incomplete source evidence stop the affected check without executing source.
- A duplicated fixture yields a candidate; its report does not demand abstraction.
- Generated/fixture classification is visible and preserves boundary enforcement.
- Complexity is a directional observation with explicit language/profile limits.
- Local and CI call the same production routine. Actual native parser fixtures
  run only after fresh full source/age/graph/byte/mode proof.
- Current real CI, child-only diff, parent/root/head and dependency limits are
  recorded. No agent merge/auto-merge or approval fallback.

## Actual proof

31 focused dependency-free tests passed after Red–Green, including reproduced
legacy Cargo table, package workspace, provider spelling/case, dangling-root,
orphan source, changed original/private driver and failed-process integrity cases.
Independent read-only review rechecked all reported fixes and cleared only the
fresh-gated synthetic parser role before execution.

At 2026-12-18T00:13:14.975700Z the full current source review completed before
39-package materialization. All 28 actual parser scenarios and four actual-AST
rule scenarios passed through the production parser routine: public boundary,
private-domain rejection (including generated labels), cycle and nonblocking
duplicate candidate. Original-driver SHA256:
`d30977c64cba996cec7cee31a0c519fb04fbc1d2349688ab446587b94c819a19`.
No application source ran. The actual checkout reports frontend N/A0, Cargo N/A0,
Rust source0 with null parser evidence; those are honest absence observations.

Parent #80 also passed its full post-ready CI50186608272 at23:55:01Z Dec17;
latest identity50186608355 and ID registry50186608436 passed. It remains owner
review/merge pending. Child current-head CI is not yet established by local proof.
