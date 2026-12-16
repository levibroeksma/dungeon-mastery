# Review evidence for a bounded change

Use the [development workflow](development-workflow.md) for specification,
Red–Green–Refactor, debugging and publication. This checklist makes its review
step concrete; it does not introduce a second workflow or approval gate.
Task/specification: [E01-M02-04](../specifications/e01-m02-04.md), proposal pending
owner acceptance. See the [endpoint example](../examples/endpoint-regression-review.md).

## Prepare a reviewable context

Pin base/head, child-only diff and source criteria. Supply the specification,
canonical standards, owned files, actual test commands/results, dependencies and
known limitations. A reviewer reads those artifacts and traces the changed
behavior rather than accepting the implementer's summary as proof. Red evidence
must fail for the intended behavior, not a syntax/import/tooling error. For prose
or configuration, missing criteria and concrete assertions are appropriate.

Where available and useful, dispatch a separate reviewer/subagent with a bounded,
read-only scope. Keep implementation and review contexts distinct; no shared Git
mutations or account configuration. Record the actual reviewer and revision,
not an invented independent approval. When unavailable, the coordinator explicitly
reviews the diff and records that limitation. Owner review/merge is always separate.

## Checklist and disposition

For each axis, record the concrete path/criterion, observation, evidence and
disposition: addressed, remaining/blocking, or inapplicable with reason. A checkbox
alone is not proof. Distinguish a specification/standards violation from a design
preference; do not broaden scope to satisfy an unrelated preference.

| Axis | Questions to resolve |
| --- | --- |
| Correctness | Does the observable boundary satisfy the criterion? Are negative, boundary/error cases covered? Did the original failing scenario pass after the fix? |
| Architecture | Are responsibilities and contracts clear and consistent with canonical boundaries? Is a change to a shared invariant justified and consumers checked? |
| Duplicates | Is equivalent validation/behavior already present? Reuse the canonical predicate where appropriate; do not create speculative abstraction or apply UI rule-of-three to security invariants. |
| Security | Could source/identity/scope/input/error handling bypass an invariant or expose secrets? Test actual affected boundaries; prose assertions do not prove runtime enforcement. |
| Costs | Any package, service, resource, deployment or ongoing operational cost? Missing pre-install evidence or owner authorization blocks that action. |
| Scope | Is every changed file needed for the approved criterion? Are dependencies, remaining work and claimed completion accurate? Keep unrelated findings separate after deduplication. |

## Debug and verify material findings

Reproduce the smallest reported symptom with sanitized inputs. Trace its boundary
and recent changes, state a falsifiable hypothesis and vary one factor at a time.
Add a meaningful regression before fixing code; retain existing expectations.
Never weaken, skip or delete a test to make a defect disappear. Refactor after
green only when justified; run the original scenario and relevant suites again.
If repeated hypotheses fail, reassess the premise/architecture before more patches.

Record the command, revision, actual exit/result and evidence link. Label synthetic
fixtures, reconstructed negative controls and mocked boundaries. A missing tool,
failed command or unavailable review remains a limitation, not green evidence.
Preserve failures and report concrete access/decision needs when independently
unresolvable; avoid secrets in logs. No package installation to bypass the gate.

## Handoff

Resolve material in-scope findings and review the resulting revision. Use the
existing [PR template](../../.github/pull_request_template.md) for test/review
results and unresolved findings, data/migration, security/cost, flags, identifiers
and dependencies. Do not duplicate templates or build a reporting dashboard.
Follow the [branch lifecycle](github-workflow.md#dependent-pr-lifecycle): green
child tests do not replace parent human merges, observed retarget or current CI.
Only the owner accepts/merges; no agent merge, auto-merge or protection bypass.

For out-of-scope observations and lightweight evaluation, use the
[finding procedure](findings.md); recording an issue does not authorize a fix.
