---
name: Foundation task
about: A bounded Epic 1 task with prerequisites, acceptance criteria and evidence
title: 'E01-Mxx-yy — <Outcome>'
labels: 'epic:01'
assignees: ''
---

## Goal and scope

Describe the concrete foundation outcome and link its approved specification,
planning source and scope notes. Do not turn an unresolved question into scope.

## Prerequisites and milestone

List task/PR dependencies and required human merge evidence. Select the matching
E01-M01–M06 milestone and milestone label, priority:P0/P1 and relevant scope label.

## Acceptance criteria

- [ ] State an observable result and how it is verified.
- [ ] Include relevant negative/boundary conditions and evidence requirements.

## Verification and evidence

Describe Red–Green–Refactor for behavior, or concrete assertions for
documentation/configuration. Record actual commands/results and limitations.

## Impact and decisions

Dependencies/pre-install gate, data/migrations, security, costs, flags and owner
choices: state the actual impact or "None". No product features, unverified
package installation or unapproved resources in Epic 1.

## Review and completion

Link the small PR and its persistent base. Keep acceptance open until evidence
and human review/merge exist. Agents do not merge or invent approval evidence.
