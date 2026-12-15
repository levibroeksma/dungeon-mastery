# Dungeon Mastery

A portfolio project supporting physical D&D sessions: campaign administration,
a digital character sheet, encounters and session notes. The planned first
release is a responsive English web app for D&D 5e (2014).

## Current execution gate

Only Epic 1 foundation work is authorized. No product features, dependency
installation or cloud provisioning yet. The repository already has an initial
commit and an approved GitHub remote; do not reinitialize it.

Read [AGENTS.md](AGENTS.md) first, then the [planning index](docs/planning/README.md),
[approved scope notes](docs/planning/approved-scope-notes.md) and the specific task.
The saved blueprint and roadmaps are reference snapshots, not evidence that
tasks or infrastructure are complete. Later approved scope notes narrow them.
Use the [core documentation templates](docs/templates/README.md) for scoped task
specifications, ADRs, existing module READMEs and architecture diagrams.

| Path | Purpose |
| --- | --- |
| apps/web | Vue 3 / strict TypeScript frontend boundary |
| apps/api | Rust Cloudflare Workers adapter and composition root |
| crates | Platform-independent Rust domain and rules code |
| db | PostgreSQL migrations and synthetic fixtures |
| infra | Minimal local, protected development and production configuration |
| docs/planning | Public planning references and scope decisions |
| docs/specifications | Scoped acceptance criteria and limitations |
| tooling | Bootstrap and project identity verification |

These are boundary guides with short READMEs. Create modules only when needed.

## Local setup

Prerequisites: existing Git, POSIX shell and Python 3.12 or later. GitHub
operations also need GitHub CLI and an isolated project credential. No package
installation or framework generator is needed for these checks.

After the bootstrap PR is merged:

```sh
git clone https://github.com/levibroeksma/dungeon-mastery.git
cd dungeon-mastery
sh tooling/verify-bootstrap.sh
python3 -m unittest discover -s tooling/tests -v
```

While reviewing an unmerged bootstrap PR, check out its branch before running
those commands. Follow [project identity setup](tooling/identity.md) before any
commit, push or GitHub mutation. The identity check must pass; missing or wrong
credentials block work. Never paste credentials into tracked files or logs.

`verify-bootstrap.sh` checks the import's structure and ignore rules offline.
It is a bootstrap acceptance check, not the later application quality gate.
Live identity verification is deliberately separate and requires GitHub access.

## Next dependencies

E01-M01-07 has live Cloud identity, credential-scope evidence and local/CI checks;
its implementation was merged in PR #1. Branch-protection setup needs owner
access under E01-M01-06; the owner has now configured and verified it. The
E01-M01-01 bootstrap was human-merged in PR #35, preserving the original AGENTS.md
instructions and appending the owner's branch decision. Subsequent architecture, standards and dependency-policy
tasks follow the [Epic 1 plan](docs/planning/dnd-dm-tool-epic-01-development-foundation.md).
The dependency gate must exist before any framework/tooling package installation.
No autonomous merges or automatic deployments.

See [current execution status](docs/planning/epic-01-execution.md) for all 32
GitHub issues, the review order and the concrete owner action.

## PR bases and branch cleanup

PRs target persistent branches: `main` during bootstrap, later `develop` for
normal work, and `main` for releases. Never target a temporary work branch.
Wait for prerequisite merges before starting dependent work. Enable GitHub's
**Automatically delete head branches** for merged work branches; protect `main`
and `develop` from deletion. Human merges remain mandatory. Configuration is
documented in [ADR 0001](docs/adr/0001-persistent-pr-bases.md); do not infer that
the settings are applied just because they are documented.
Automatic head deletion and the owner's `protected-branches` ruleset are now
verified. **Require branches to be up to date before merging** is enabled, and
**Project identity** from GitHub Actions is a required check. The effective
`main` rules confirm enforcement; PR #35's head was deleted after human merge.

Follow the [GitHub contribution procedure](docs/contributing/github-workflow.md)
for the PR/task templates, classification, readiness evidence and human merge.
