# Web

Vue 3, TypeScript strict. Domain-oriented features and a just-in-time shared design system. Framework setup follows the dependency gate and the approved frontend architecture.

## Architecture proposal

[the pending frontend ADR](../../docs/adr/frontend-architecture.md) defines the proposed
feature/import boundaries, shared UI/token ownership, reuse examples and
accessibility/responsive/verification guidance. Its illustrative structure is a
design map; this directory has no generated frontend or empty future modules.

Domain components, state and composables stay with their feature. Pages/layouts
compose public feature interfaces. Generic design-system components and technical
shared utilities do not import domain UI, stores or business rules. Native
elements and only the needed generic atoms/molecules/organisms grow from real
use. Keep semantic color/typography/spacing tokens generic; concrete values wait
for actual UI. Rule of Three applies to equivalent UI responsibilities, while
security/contracts/invariants keep one authoritative source earlier.

## Verification boundary

Initialize with strict TypeScript only after the pre-install dependency gate.
Actual component behavior, keyboard/focus/accessible names, English responsive
layouts and reviewed visual baselines need evidence once UI exists. No compile,
browser, screenshot or accessibility-conformance result is claimed by this
README. Exact packages and the minimal test harness follow M04/M03 and later
frontend tasks, not an unchecked generator.

See [the task specification](../../docs/specifications/e01-m01-03.md) for this
bounded design's acceptance criteria. Owner review/merge is still pending.
