# Development workflow

This is the primary reusable workflow for specification, TDD, debugging, review
and verification, independent of any AI provider/plugin. Start with the
[instruction hierarchy](agent-instructions.md) and [coding standards](coding-standards.md).
The [selection ADR](../adr/minimal-agent-workflows.md) compares optional Matt
Pocock and Superpowers references and records availability/licence limitations.
It is rationale, not an alternative workflow. Owner review/merge remains pending
for this proposal. No external skill/tool installation is required.

For splitting approved criteria into bounded tasks and dependent PRs, use the
[task-decomposition procedure](task-breakdown.md) and its technical example.
Default to one task and one PR with its complete working outcome and evidence.
Internal implementation or agent boundaries do not require separate PRs. Use the
linked procedure for the limited reasons to split delivery.
This guide remains the primary implementation/debug/review workflow.

## 1. Establish the task and specification

Read the live issue/PR, current owner decisions, applicable source instructions
and existing code/docs before asking questions. Record goal, observable criteria,
scope, dependencies, parent/root base and verification limits using the existing
[specification template](../templates/specification.md). Use a small plan with
concrete files/interfaces when helpful; write an ADR for consequential choices.

Reuse accepted answers and choose routine implementation details within the
approved scope. Ask the owner only for missing material decisions/access or a
change to scope, security, costs or authorization. Do not create a second approval
ceremony from an external reference. A dependent draft records every prerequisite
and remains draft until all required human merges/readiness checks are verified;
its primary branch base does not silently remove an additional dependency.

## 2. Implement a behavior slice with Red–Green–Refactor

Identify an observable public boundary and an independently expected result.
Write one meaningful failing behavior test, run it and understand the failure.
Implement the smallest change that satisfies that criterion; run the relevant
checks. Refactor only after green when it clarifies a real responsibility, then
verify again. Avoid implementation-mirroring assertions or test-only production
APIs. For prose/configuration, show the missing criterion and concrete passing
assertions instead of invented application tests or permanent tests of wording.

Do not install a dependency, scaffold a product feature or broaden a module to
satisfy a future-only design. Use the canonical standards and dependency gate;
this workflow is not permission to bypass them. Stop the affected operation if
required credentials or pre-install evidence are missing; independent authorized
work may continue without credential fallback or a claimed green result.

## 3. Debug from a reproducible symptom

Build the smallest repeatable check that catches the actual reported symptom.
Record the input and observed/expected outcome with secrets removed. Trace the
relevant boundary/data flow and recent change, formulate falsifiable explanations,
and test one factor at a time. Add a regression at the appropriate boundary
before the fix where code behavior is involved. Re-run the original scenario,
not only a narrower fixture, and remove temporary instrumentation afterward.

If reproduction, access or evidence is unavailable, report the specific limit
and the required owner input; do not guess a fix or log secrets to obtain proof.
Repeated failed hypotheses are a reason to reassess assumptions/architecture,
not to accumulate unrelated patches or hide a failing case.

## 4. Review the scoped diff

Pin the actual base and head. Review the requirements/specification axis and
the documented-standards axis, plus boundary/security, compatibility and cost
impacts. Identify missing behavior, unrequested changes and weak evidence. Match
findings to a concrete file/criterion and distinguish violations from judgement.

Use an independent reviewer/subagent where available and useful, with the exact
diff, specification and relevant canonical constraints. Parallel reviewers need
isolated scopes; they do not merge. Record who actually reviewed and any review
limitations. If no separate agent is available, perform an explicit coordinator
review and disclose that it is not independent acceptance. Fix material findings,
verify changes and retain the owner's final PR review/merge action.

Use the [review checklist and evidence procedure](review-procedure.md) for the
six review axes, finding dispositions and a reproducible worked regression log.

## 5. Verify and publish with evidence

Run checks that prove the changed criteria at the current revision, read results
and report failures/omissions honestly. Widen testing when a changed boundary,
failure or unresolved concern warrants it. Use the existing commands in the
[instruction guide](agent-instructions.md#choose-checks-that-exist), not imagined
npm/Cargo/browser/DB commands. A prose assertion cannot prove runtime security.

Follow the [PR lifecycle](github-workflow.md#dependent-pr-lifecycle): identity
before each mutation, scoped diff, actual base/parent relationships, live-target
freshness and real current-head CI. New IDs stay pending; root-main CI assigns
them. Do not mark a dependent child ready from green tests alone while any
prerequisite remains unmerged. No agent merge, auto-merge or protection bypass.

Use the [PR template](../../.github/pull_request_template.md) to record scope,
actual commands/results, remaining limits, dependencies, impacts and review.
Only request owner action for a genuinely ready PR or a concrete blocking need;
do not repeat an unchanged request. A draft is not completion of its full issue.

## Reusable handoff example

For a metadata-validation bug: name the originating criterion and exact failing
input; select the public metadata API as the behavior boundary; pin base/head and
owned files; reproduce the wrong timestamp result; add the negative case before
correcting the parser; rerun the original input and relevant suite; review both
spec and standards; record actual CI and any unmerged parent. This is an example,
not a claim that a new bug, fixture, deployment or external tool was executed.
The same sequence works directly from repository documents when no named skill
or subagent is available.
