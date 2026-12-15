# Architecture decision register

Use an ADR for consequential boundary, provider, security, cost or workflow
choices. Routine implementation details can stay in a focused task specification.
Use the [ADR template](../templates/adr.md); core templates are indexed
[here](../templates/README.md).

| ID | Decision | Status / acceptance evidence |
| --- | --- | --- |
| 0001 | [Persistent PR bases and automatic work-branch deletion](0001-persistent-pr-bases.md) | Accepted by the owner; implementation/evidence in PR #35 |
| 0003 | [Domain-oriented frontend and just-in-time design system](0003-frontend-architecture.md) | Proposed for E01-M01-03 / #5; human review/merge pending |
| 0004 | [Verify GitHub base integrations separately from work committers](0004-verified-github-base-integrations.md) | Accepted by the owner in PR #42; 0002 is reserved by PR #39 |

Use a unique next available number. Reserve/check it against existing open PRs
before publication; add an index entry when introducing an ADR. Keep accepted
decisions and their history; a replacement links both directions rather than
silently rewriting the old decision's rationale.

- **Proposed:** a candidate choice; open questions and missing evidence visible.
- **Accepted:** owner decision or human acceptance evidence is linked. A filename,
  agent-written status or passing test alone does not establish approval.
- **Superseded:** a later accepted ADR replaces the choice; link it.
- **Rejected:** retain the considered option and reason if it informed the work.

State unresolved questions explicitly. A proposed alternative never overrides
an accepted decision, [approved scope note](../planning/approved-scope-notes.md)
or the owner's current instruction. [The blueprint](../planning/dnd-dm-tool-project-blueprint.md)
is context, not a duplicate decision register. See [Epic 1 M01-05](../planning/dnd-dm-tool-epic-01-development-foundation.md)
for the bounded documentation task.
