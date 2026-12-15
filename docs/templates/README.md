# Core templates

Use the smallest document that covers the task. These are source templates,
not extra modules or a documentation platform. Replace placeholders before
submitting an instantiated document for acceptance.

| Template | Destination / purpose |
| --- | --- |
| [ADR](adr.md) | docs/adr: a consequential architecture or workflow decision |
| [Task specification](specification.md) | docs/specifications: scope and testable acceptance criteria |
| [Module README](module-readme.md) | An existing module: responsibility, interface and verified local commands |
| [Architecture diagram](architecture.md) | A relevant ADR/spec: boundaries and explicit arrow semantics |

The [ADR register](../adr/README.md) defines statuses, pending IDs and the CI catalogue. The existing
[ADR 0001](../adr/0001-persistent-pr-bases.md) is a real accepted example; its
owner decision must not be inferred merely from a file being present.

Start from the [approved scope notes](../planning/approved-scope-notes.md) and
the relevant [Epic 1 task](../planning/dnd-dm-tool-epic-01-development-foundation.md).
Use the [blueprint](../planning/dnd-dm-tool-project-blueprint.md) for context.
Link those references instead of duplicating their requirements. A template
does not authorize new scope, dependencies, cost or infrastructure.

Draft a focused specification before implementation. Match verification to its
observable criteria: Red–Green–Refactor for behavior, concrete assertions for
documents/configuration. Record actual commands/results and limitations. Keep
open questions visible rather than choosing an unapproved answer silently.
All changes follow [AGENTS.md](../../AGENTS.md), including identity checks,
persistent PR bases, prerequisite human merges and no autonomous merge.
