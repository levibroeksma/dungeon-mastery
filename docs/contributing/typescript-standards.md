# TypeScript and Vue conventions

Canonical language rules, extracted from accepted E01-M01-04 standards without
changing their requirements. Use [shared standards](coding-standards.md) for the
applicable contracts, security, UTC/logging, complexity and exception invariants.
These rules do not install packages or initialize the application.

TypeScript uses strict: true when initialized. Use PascalCase component/type
names and camelCase functions/values; names express domain meaning. Type props,
events and public interfaces. External input starts as unknown and is narrowed
through authoritative validation. Avoid any, unchecked assertions, non-null
assertions and suppressed type errors as substitutes for missing contracts.
An unavoidable external typing gap needs a narrow adapter and documented/tested
conversion, not weakened project-wide strictness. Keep domain UI local; pages
compose public interfaces and generic design-system components stay domain-free.

## UI reuse

Rule of Three: one or two equivalent UI interactions may remain local; the
third equivalent interaction requires shared reuse. Three labeled input
controls can justify one primitive; visually similar cards with different
behavior do not justify a universal configurable card. Security/contracts/
invariants keep one authoritative source before duplicate implementations drift.
A generic progress bar has display inputs; character-specific HP logic stays
in its domain. Frontend validation provides timely feedback; it is not
authorization or the sole semantic check.
