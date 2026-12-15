# Architecture decision register

Use an ADR for consequential boundary, provider, security, cost or workflow
choices. Routine details can stay in a focused task specification. Use the
[ADR template](../templates/adr.md); [core templates](../templates/README.md).

## Identifiers and stable links

New ADRs use a descriptive slug such as `frontend-architecture.md`, heading
`# ADR pending — <Title>` and a separate `ID: pending` line. Do not reserve a
number or add a row here in a work branch. Link the stable source path.
Identifiers and decision-acceptance status are independent.

The [ID registry CI](https://github.com/levibroeksma/dungeon-mastery/actions/workflows/identifiers.yml)
checks pending proposals. Only after an owner merge into main does its push run
publish final IDs in its log and job summary, keyed by immutable revision.
The latest successful main push run is the current catalogue. Source filenames
and pending markers remain stable; they are resolved through that catalogue,
not rewritten by a bot. A local `tooling/identifiers.py` run is a preview only.

Allocation follows first-parent main merge order, then path order for multiple
new ADRs in one merge. Reruns and workflows completing in a different order
cannot allocate a second ID. Existing assignments are never reused; preserve
assigned source paths, and supersede instead of deleting/renaming history.
The general rule also applies to future collision-prone ID namespaces; see the
[specification](../specifications/ci-identifiers.md). Add their concrete CI check
when needed rather than introducing an unused generic allocation service.

Legacy IDs and links are retained: [0001](0001-persistent-pr-bases.md),
[0002](0002-backend-boundaries.md), [0004](0004-verified-github-base-integrations.md).
The first new merged pending ADR receives 0005; old gaps are not reused.
The fixed legacy baseline is main commit f2343de5bbb06598d22ada5126ff4f67027814a1.

## Decision status

- **Proposed:** a candidate choice; open questions and missing evidence visible.
- **Accepted:** owner decision or human acceptance evidence is linked. A filename,
  assigned ID or passing test alone does not establish approval.
- **Superseded:** a later accepted ADR replaces the choice; link it.
- **Rejected:** retain the considered option and reason if it informed the work.

State unresolved questions explicitly. A proposed alternative never overrides
an accepted decision, [approved scope note](../planning/approved-scope-notes.md)
or the owner's current instruction. The [blueprint](../planning/dnd-dm-tool-project-blueprint.md)
is context. Keep decision history and link replacements in both directions.
