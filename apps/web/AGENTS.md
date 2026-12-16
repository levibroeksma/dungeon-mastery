# Web scope

For work in `apps/web/`, apply root controls and read the local [README](README.md).
For TypeScript/Vue changes, read [shared standards](../../docs/contributing/coding-standards.md)
and [TypeScript/Vue conventions](../../docs/contributing/typescript-standards.md).
When the task also changes Rust/Worker code, read that affected scope too.

Follow the affected [frontend boundaries](../../docs/adr/frontend-architecture.md):
keep domain components/state/composables local; pages compose public feature
interfaces; generic shared UI/utilities do not import domain UI or business rules.
Grow the design system from actual equivalent uses, not speculative component
folders. Load [data isolation](../../docs/adr/data-tenant-isolation.md) for affected
access/hidden-data behavior; browser validation is never authorization.

When UI and its tooling exist, verify relevant component behavior, keyboard
interaction, focus, accessible names and responsive English layouts. Record
visual evidence and the build/browser/accessibility checks actually run. Initialization still waits for the
full dependency gate; do not run a generator to make a task appear implemented.
