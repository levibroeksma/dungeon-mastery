# ADR pending — Domain-oriented frontend and just-in-time design system

ID: pending
Status: Proposed. Date: 2026-12-15 (UTC). Task: E01-M01-03 / #5.
Specification: [frontend architecture](../specifications/e01-m01-03.md).

## Context

The [blueprint §4.2](../planning/dnd-dm-tool-project-blueprint.md) specifies Vue 3,
strict TypeScript, domain-oriented features, pages/layouts and Atomic Design
inside the generic design system. The [approved scope notes](../planning/approved-scope-notes.md)
require that design system to grow from actual needs. Current work is the
architecture definition; no UI, framework installation or product feature exists.

## Options

| Option | Benefit | Cost / limitation |
| --- | --- | --- |
| Global components/services/stores by technical type | Small initial directory vocabulary | Related feature state and behavior become scattered; generic/domain ownership is less visible |
| Cohesive domain features with a small shared design system | Feature ownership and generic boundaries remain explicit | Public interfaces and shared responsibilities need review |
| A complete component library and global state platform first | Upfront inventory and conventions | Builds components/state abstractions before a concrete UI requires them |

## Decision and reasoning

Propose cohesive domain modules, pages/layouts for composition, technical shared
utilities and a just-in-time generic design system. Apply atoms/molecules/
organisms only within that generic system, not as a second organization scheme
for every domain. A domain owns its feature components, composables, state and
public entry point when they are needed. No global store or routing library is
selected by this ADR.

Decision evidence: pending owner review/merge. The accepted Vue/strict-TS stack
and YAGNI scope remain authoritative; this proposal supplies their boundaries.

## Structure and import boundaries

The following is an illustrative layout, not created modules or empty directories:

```text
apps/web/src/
  domains/<domain>/  feature components, state/composables and public interface
  design-system/    only needed atoms/molecules/organisms and tokens
  pages/            compose public feature interfaces for a page
  layouts/          shared page structure and navigation presentation
  shared/           actual technical utilities/contracts/infrastructure
```

Arrows below mean allowed **compile-time imports**, not runtime network calls.
Only use an allowed dependency when a concrete need exists.

```mermaid
flowchart LR
  Composition["pages / layouts"] --> Domain["domain public interface"]
  Composition --> Design["generic design system"]
  Domain --> Design
  Domain --> Shared["technical shared code"]
  Design --> Tokens["design tokens"]
  Design --> Shared
```

| Scope | Allowed imports / ownership | Forbidden coupling |
| --- | --- | --- |
| Domain | Own feature components/composables/state; generic design system; technical contracts/client utilities | Another domain's private files/state/storage; imports that form a cycle |
| Design system | Needed generic Vue UI, tokens and pure technical helpers | Domain models, domain stores, business rules, feature-specific API calls or permissions |
| Shared technical code | Necessary transport/contracts/technical utilities independent of UI feature modules | Importing domain UI/state or becoming a catch-all business-logic directory |
| Pages/layouts | Public domain interfaces and generic UI composition | Copying business rules or reaching through private domain internals |

A genuine cross-domain dependency uses an explicit public interface and remains
acyclic. Otherwise compose through the page/use-case boundary instead of deep
imports or a speculative event bus. Expose the minimum public API; an index
file is not permission to export all implementation files. Architecture import/
cycle enforcement is later M03-02 work, not claimed implemented by this design.

Use TypeScript `strict: true` when the frontend is initialized. Type props,
events, state and public contracts; treat external input as unknown until
validated/narrowed at the boundary. Do not hide missing contracts behind `any`
or assertions. Exceptional untyped integration needs explicit reasoning/review.
Use the authoritative API contract when it exists rather than parallel manual
contract definitions. Exact tools/config versions follow the dependency gate.

## Generic versus domain examples

A generic progress bar accepts display values and an accessible label. An
HP tracker owns character-specific interactions and composes that primitive;
the primitive must not import character types, permissions or HP calculations.
Likewise, a campaign-specific form stays in its domain even when generic field
controls or layout primitives are reusable. These are ownership examples only;
no character/campaign UI is implemented in this foundation task.

## Rule of Three and authoritative logic

One or two equivalent UI implementations may stay local. At the third equivalent
responsibility, extract/reuse a shared component so behavior does not drift.
Three equivalent labeled text-field interactions can justify one shared control;
three visually similar cards with different responsibilities do not automatically
justify a configurable universal card. Review semantics, not only copied markup.

Security, API contracts, shared types and authoritative business invariants use
one source before a third copy creates risk. Backend authorization and the Rust
rule calculations remain authoritative; frontend visibility is not authorization
and browser calculations must not fork that rules implementation. Local input
feedback can improve UX, with server-side validation still mandatory. A required
shared security/contract responsibility is not deferred by the UI reuse rule.

## Tokens and just-in-time components

Put the actual generic color, typography and spacing vocabulary in design tokens.
Prefer semantic roles such as text, surface and focus over repeated raw values.
Create only roles used by a real component; concrete values/palette are chosen
and reviewed with that UI. Keep domain mappings (for example HP-specific state)
in the feature rather than making generic tokens depend on game concepts.
Do not create theme switches, a component catalogue or a token engine ahead of
need. Native semantic elements are the starting point; generic wrappers earn
their place through actual behavior/style needs or equivalent reuse.

## Accessible English responsive UI

- User-facing text and accessible names are English. Use plain user-level error
  messages; provider exceptions/internal traces do not become UI copy.
- Prefer native buttons, inputs and landmarks. Controls need visible labels or
  meaningful accessible names; errors must be associated with their input.
- Make interactions keyboard-operable with visible focus and a logical order.
  Preserve sensible focus after dialogs or significant view changes; do not
  rely only on hover, pointer input, color or an icon to convey information.
- Review contrast and readable text for the actual chosen token values using
  applicable WCAG guidance. This ADR does not claim complete WCAG certification.
- Start with narrow content layouts, then adapt to available width and actual
  content needs. Validate representative phone/tablet/desktop widths, touch and
  keyboard access, readable reflow, long English text and relevant zoom behavior.
  Record the actual viewports/devices used; do not invent a fixed breakpoint
  system or claim every device is covered.

## Behavioral and visual verification goals

For a real component, define observable interactions and relevant disabled,
loading, empty/error states. Use behavioral assertions for input/events/state,
accessible names, keyboard behavior and focus as applicable. Pair automation
with a targeted keyboard/accessibility review rather than inferring accessibility
from a screenshot. Document unavailable tooling or checks not performed.

Use deterministic synthetic fixtures and record viewport/font/state assumptions
for screenshots. Establish the first visual baseline with human review, inspect
meaningful changes, and never auto-accept a new baseline to hide a regression.
Visual checks supplement behavior/semantics; they do not prove authorization or
data integrity. Add only the component/test harness needed by the actual feature.
Do not select/install test libraries or arbitrary visual/performance thresholds
in this architecture task. M03 and later frontend tasks provide executable proof
after the M04 gate; no browser/compile/screenshot success is claimed here.

## Consequences and open questions

Feature behavior and generic presentation have explicit owners; shared UI grows
with demonstrated need. The cost is reviewing public interfaces and reuse
decisions so shared code stays small and domain-private details do not leak.

Exact package versions, router/state/test tooling, actual component inventory,
visual values and feature-specific acceptance remain their later implementation
tasks. They do not block this boundary proposal. No product feature, package,
generated module, infrastructure, migration or deployment is introduced.

Supersedes / superseded by: None.
