# Planning references

Read in this order:

1. The repository's existing [AGENTS.md](../../AGENTS.md) and the owner's current
   task authorization.
2. [Approved scope notes](approved-scope-notes.md), which narrow conflicting
   older planning scope, including [ADR 0001's branch lifecycle decision](../adr/0001-persistent-pr-bases.md).
3. [Epic 1](dnd-dm-tool-epic-01-development-foundation.md) for task dependencies
   and acceptance criteria; [blueprint](dnd-dm-tool-project-blueprint.md) for context.
4. [Epics 2–8](dnd-dm-tool-epics-02-08-global-task-roadmap.md) only as future context.

The three dated Dutch planning documents and approved notes came from the
owner-supplied `dnd-dm-tool-bootstrap.zip` (SHA-256
`38a443f9628859c720a4a385f9a643caa975a30e652e8aa093bedc7bb57900b2`).
Their descriptions of a repository without commits/issues are historical.
Current execution evidence belongs in task specifications and PRs. Do not mark
snapshot checkboxes complete merely because files were imported.
See [the execution record](epic-01-execution.md) for current issues and blockers.

## Public-content review

The import contains project requirements, design proposals and scope decisions.
It contains no campaign records, player identities, credentials, connection
strings, private keys or real infrastructure identifiers. Example configuration
contains comments only. No licensed D&D content has been imported.

Public copies replace the unrelated default desktop account name with
`<default-desktop-account>` and generalize the owner's existing startup-account
and subscription references. Actual plan limits, secret values and private
account setup stay outside the repository. Non-secret grant categories and
their verified limitations are recorded in the execution record. The original
archive and its alternative AGENTS.md are not committed. The repository's
original AGENTS.md instructions are preserved verbatim; the owner's later branch
decision is appended as a distinct section. The planning snapshots have additive
references to that later decision; older requirements are not silently replaced.
Markdown hard breaks use backslashes instead of trailing whitespace; their
rendered meaning is preserved.

## Scope decisions that apply now

Simple flags; basic complexity/duplication signals; minimal infrastructure
configuration; short PR evidence and logs; basic performance checks around first
sessions; a one-off pure rules-library WASM check when that library exists.
The real Rust Worker still needs its target build/runtime check. Core templates
only. No dashboards, continuous benchmarks, full IaC, permanent staging or
product features in this import. Exact dependency versions and provider adapters
remain undecided until their policy and technical-proof tasks.
PRs target persistent integration branches, dependent work waits for prerequisite
human merges, and merged work heads are deleted automatically. Persistent bases
remain protected. See ADR 0001 for setup and the explicit unverified settings.
