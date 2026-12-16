# Web scope

Applies only within `apps/web/`; inherit root controls. Read the local [README](README.md),
[shared standards](../../docs/contributing/coding-standards.md) and
[TypeScript/Vue conventions](../../docs/contributing/typescript-standards.md).
No Rust/Worker instructions are needed unless the task also changes that boundary.

Follow the affected [frontend boundaries](../../docs/adr/frontend-architecture.md):
keep domain components/state/composables local; pages compose public feature
interfaces; generic shared UI/utilities do not import domain UI or business rules.
Grow the design system from actual equivalent uses, not speculative component
folders. Load [data isolation](../../docs/adr/data-tenant-isolation.md) for affected
access/hidden-data behavior; browser validation is never authorization.

Once UI exists, verify relevant component behavior, keyboard/focus/names,
responsive English layouts and visual evidence. Do not claim build/browser or
accessibility checks before tooling exists. Initialization still waits for the
full dependency gate; do not run a generator to make a task appear implemented.
