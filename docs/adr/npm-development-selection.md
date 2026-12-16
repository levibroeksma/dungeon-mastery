# ADR pending — Select root development dependencies, exclude publisher tools

ID: pending

Status: Proposed. Date: 2026-12-16 UTC. Tasks: #21 follow-up / #15 prerequisite.
Specification: [selected npm graph](../specifications/e01-m04-02-npm-selection.md).
Owner acceptance/merge pending; no new package installation approved by this ADR.

## Context and options

The first npm gate compared normal/dev/optional declarations at every package
position. That conservative rule rejects legitimate installed packages whose
publisher uses development ranges or tools. Those publisher tools are not in
normal npm ci's selected install graph, even when root dev dependencies are
included. The policy requires every **selected** version, including root-dev
transitives, to pass; it does not require installing a publisher's build workspace.

| Option | Consequence |
| --- | --- |
| Keep all-package dev recursion | Remains fail-closed but rejects ordinary tool packages for edges npm never installs |
| Ignore all dev declarations | Incorrectly exempts selected root tools and their runtime chains |
| Use explicit root/installed positions and include root dev | Matches the supported single-root npm mode; preserve checks for every selected edge |

Propose the third option. Root normal/dev declarations stay exact and fully gated.
Installed package lock/registry/archive positions exclude their own dev edges;
these fields still need declaration shape, not exact-version/existence approval
for unused tools. Extra unreachable lock records remain rejected. Peer, bundle,
workspace, source, optional/platform and range-resolution limitations are not
expanded. Native commands use explicit --include=dev and record this selection.

## Source and verification

Primary source: npm CLI v11.19.1, immutable commit
`3acf9a784798094a5feb43c2e1898429dd667cb6`:

- [Arborist root/top dev loading](https://github.com/npm/cli/blob/3acf9a784798094a5feb43c2e1898429dd667cb6/workspaces/arborist/lib/node.js#L924)
- [include/omit configuration](https://github.com/npm/cli/blob/3acf9a784798094a5feb43c2e1898429dd667cb6/workspaces/config/lib/definitions/definitions.js#L1010)
- [package-root dev installation](https://github.com/npm/cli/blob/3acf9a784798094a5feb43c2e1898429dd667cb6/docs/lib/content/configuring-npm/package-json.md#L715)

Root workspace/global special cases in Arborist are not imported: those modes
remain unsupported. Sources were read as metadata, no npm source/tool installed.
The real offline fixture verifies behavior on the provided local/CI npm version;
a source citation alone is not runtime proof or a tool provenance attestation.

The fixture includes independent normal and root-dev runtime chains plus absent
publisher tools declared with ranges/URLs and conflicting published dev pins.
All selected archives/metadata must pass first; missing/young/root-dev runtime
proof blocks before any native process. The fixed mode must install root dev
under a production caller environment while excluding publisher-only tools.

Consequences: fewer false rejections, no exemption for selected dependencies or
package scripts. The TypeScript metadata-size limit is a separate open transport
issue; the current cap stays. Materialization remains distinct from compilation
or execution of installed package code. Only locally generated fixture packages were installed; no external package was
acquired or approved.
Decision evidence: pending owner review/merge. Supersedes only the earlier
all-position dev-union rule in the linked npm specifications, not their other
checks or historical evidence. ID stays pending; source path remains stable.
