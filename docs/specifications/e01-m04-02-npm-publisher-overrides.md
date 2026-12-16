# npm publisher override selection — #21 / #15 prerequisite

Status: prepared for owner review. Base main e7b472f includes owner-merged #68.
The supported profile keeps root dependency overrides unsupported. npm ignores
an installed package publisher's own overrides; our installed-lock, registry and
archive declaration selection must follow that contract instead of treating
those inert declarations as root resolution instructions.

## Primary-source contract

npm CLI v11.19.1 commit `3acf9a784798094a5feb43c2e1898429dd667cb6`,
[package.json docs lines 866–875](https://github.com/npm/cli/blob/3acf9a784798094a5feb43c2e1898429dd667cb6/docs/lib/content/configuring-npm/package-json.md#L866):
overrides are only considered in root package.json; installed-dependency
(including workspace) overrides do not affect resolution. This does not authorize
workspaces here: their separate unsupported-field check remains intact.

## Observable criteria

- Root/default `read_npm_exact_pins` rejects any overrides field, even empty.
  Root manifest/lock overrides reject before metadata lookup/download/native code.
- Installed calls (`include_dev=False`, already used for locked nodes, registry
  version records and archive manifests) ignore an overrides object. Require its
  basic object/key shape, without interpreting nested publisher resolution rules.
- Published overrides cannot replace selected normal runtime pins or make an
  orphan lock entry reachable. Root dev selection and all existing age/source/
  graph/peer/workspace/bundle/optional/JSON constraints remain unchanged.
- The existing disposable selection fixture includes conflicting publisher
  overrides in its installed lock entry, registry records and archive manifests.
  Actual offline npm twice must keep the original selected runtime/root-dev
  payloads and frozen lock, with no hooks or publisher-only package installation.

## Verification and limits

Meaningful tests first fail with ignored publisher overrides rejected; then pass
through graph/registry/archive boundaries. Negative tests cover root context,
malformed override shape and unsupported sibling semantics. Run the existing
native npm selection test, relevant/full stdlib suites, bootstrap and diff checks.
No external package/TypeScript install, registry/tarball lookup, new workflow,
transport-size adjustment, resolver or install mode is introduced. Parent core
age/integrity/48-hour checks and real registry proof are not waived.
