# ADR pending — Ignore installed npm publishers' override objects

ID: pending
Status: Proposed; owner review/merge pending. Date: 2026-12-16 UTC. Related work: #21 and the #15
TypeScript prerequisite. Specification:
[publisher override selection](../specifications/e01-m04-02-npm-publisher-overrides.md).

## Context and source contract

The installed-package declaration reader rejected every overrides field, even
though these fields are not resolution instructions in the selected native npm
mode. The metadata-only TypeScript 5.9.3 version response observed by the
coordinator has published overrides and dev tooling but no runtime dependencies.
That response is not publication-age evidence or approval to install TypeScript.

The pinned [npm CLI v11.19.1 documentation](https://github.com/npm/cli/blob/3acf9a784798094a5feb43c2e1898429dd667cb6/docs/lib/content/configuring-npm/package-json.md#L866)
says overrides are considered only in project-root package.json, not in installed
packages (even workspaces). This is a selection rule, not a reason to enable
workspace behavior, peers, source overrides or arbitrary npm resolution here.

## Options and proposed decision

Retaining unconditional rejection blocks legitimate packages because of inert
publisher configuration. Implementing root override resolution would broaden
our conservative exact-pin profile and require distinct graph/source proof.
Instead, ignore an installed publisher's overrides object while retaining root
rejection. Require a JSON object with nonempty string keys; nested values are
not interpreted or granted authority. Malformed outer shape remains rejected.

Use the existing explicit root/installed context (`include_dev=True` at root,
False for installed records); do not introduce a public install-mode flag or
change callers independently. Locked entries, registry version records and
archive manifests already use the same canonical helper. Selected normal pins
and root dev chains remain authoritative even when a publisher override names
the same package with another version. Root overrides remain unsupported,
including empty objects, and fail before metadata/native operations.

## Consequences, verification and limits

The shared predicate changes narrowly; supported graph/age/source/integrity
checks and unsupported peer/workspace/bundle/optional behavior remain intact.
No JSON parser is relaxed. Selection fixtures include conflicting overrides in
installed lock metadata, registry records and archive manifests. Actual native
offline npm must install the original checked runtime/root-dev payloads twice,
with the unchanged lock and suppressed hooks. Negative cases retain rejection
for malformed objects, root overrides, unsupported sibling fields and missing/
young/mismatched selected versions.

No dependency download, TypeScript install, workflow/transport-size change,
resolver capability or new package permission is part of this decision. The
source contract and fixture proof do not replace fresh registry publication-age
and artifact proof for any real package. Existing metadata bounds can still
reject large packuments; that is separate work. Supersedes only unconditional
installed-publisher override rejection; no existing ADR is renumbered.

Open questions: none blocking this bounded selection correction. Final ID comes
from main CI; source links use this stable path.
