# From specification to bounded tasks

This procedure turns approved scope into traceable work. It complements the
[development workflow](development-workflow.md), which remains the primary
implementation/debug/review procedure; do not copy its steps into parallel rules.
Task/specification: [E01-M02-03](../specifications/e01-m02-03.md). See the
[dependencycheck example](../examples/dependency-proof-breakdown.md) for a technical
trial feature and coverage map. This procedure is proposed for owner acceptance.

## Establish the source, not new requirements

Read the current owner request, live issue, approved scope notes and relevant
specification/decisions. Record the exact source/criterion revision used. Separate
already approved requirements from proposed design details, assumptions and open
questions. A previously checked planning box or agent-authored document does not
prove human acceptance. Do not reopen settled decisions or require an extra
approval ceremony for routine details already within the authorized task.

If the scope is unclear, identify the concrete criterion and alternatives whose
answer changes the work. Pause that affected action for owner input; independent
authorized work can continue. Do not manufacture a product requirement, security
exception, paid resource or implementation choice that belongs to a later proof.

## Split by observable result

List the specification criteria, then choose the smallest coherent result that
can be implemented, verified and reviewed independently. Define the boundary
between units: what each consumes, produces and explicitly does not establish.
Do not split solely by arbitrary file/LOC counts or fabricate empty architectural
layers. A useful slice can be small without pretending it completes the full goal.

For each unit, record a testable result and negative case where relevant, owned
files/boundaries, dependencies and expected evidence. Put prerequisites before
the consumers that rely on them; detect cycles or unresolved shared contracts.
Parallel units need disjoint ownership and a real independence argument. Multiple
unmerged dependencies remain dependencies even if a PR has only one base branch.

Map every source criterion to at least one unit and its evidence. Mark remaining
or unsupported work explicitly; an uncovered criterion is not permission to
invent an implementation. Cross-cutting security/contract invariants stay in
their canonical source and apply to every affected unit, rather than being
postponed to a final cleanup task. Reuse existing issues/subscopes before opening
new ones; track unrelated findings separately only after deduplication.

The default delivery boundary is one approved task and one PR with its complete
working result and evidence. Keep implementation phases, TDD cycles and parallel
agent assignments inside that PR. Split delivery only for a required preceding
owner decision or a result that is useful and verifiable independently. Explain
that reason and the remaining task criteria in each resulting PR. File size,
layer boundaries or agent count alone do not justify another owner review.

## Minimum task record

Use the existing [foundation issue template](../../.github/ISSUE_TEMPLATE/foundation-task.md)
and [specification template](../templates/specification.md), with concise fields:

| Field | Required content |
| --- | --- |
| Parent and authorization | Feature/technical proof, live issue/specification link and exact source criteria; approved versus proposed state |
| Milestone | Actual existing milestone/task ID from the approved roadmap; do not invent a release/version/date |
| Bounded outcome | Observable behavior/artifact, owned paths, inputs/results and explicit remaining scope |
| Dependencies | Every required issue/PR/result, parent revision, intended root base and independence/parallel ownership |
| Acceptance/evidence | Relevant source/local criteria, negative cases, actual command or documentation assertion and known limits |
| Risk/autonomy | Data/access/security/cost/dependency impact and concrete stop decisions; identify missing evidence |
| Delivery | Small PR, scoped diff and review evidence, actual CI/freshness and human merge status |

Local criterion labels are scoped to their specification, not new global ID
reservations. Use descriptive work-unit slugs until the tracker/CI assigns any
new globally unique identifier. Do not create duplicate tracker issues merely
to mirror a documentation table or reserve numbers in shared indexes.

## Autonomy and stop conditions

| Situation | Proceed / stop behavior |
| --- | --- |
| Routine file/interface choice inside approved scope | Agent may choose, explain and verify it; no repeated owner confirmation |
| Unknown requirement or changed acceptance/risk | Stop affected unit; present the precise decision/alternatives, source criterion and consequences |
| Missing/wrong/unverifiable identity or repository access | Block mutation without credential fallback; preserve work and report concrete access need |
| Dependency/package/tool needs unproven pre-install evidence | Block download/install/execution; metadata-only investigation within scope is not approval |
| New resource, deployment, paid service or security exception | Obtain explicit owner decision before that action; do not infer permission from a task split |
| Failed test, unsupported resolver or incomplete evidence | Keep the criterion open; diagnose or report the specific limit rather than fabricate green acceptance |
| Parent design changes while child is drafted | Reassess the child's assumptions, diff and tests; do not treat the old parent result as final |

## Implement, review and close with traceability

Follow the existing development workflow for each slice. A task moves from a
specified outcome to implementation, a draft PR and review readiness only with
appropriate evidence. Child drafts may target real prerequisite branches under
[the branch lifecycle](github-workflow.md#dependent-pr-lifecycle); readiness still
requires all prerequisite human merges, observed retarget, current live target,
scoped diff and actual current-head CI. Parents merge top-down; agents never merge.

A PR explains which criteria it fully satisfies, which it only supports and
what remains. Keep a full task open when its acceptance includes unimplemented
integration, proof or operational paths. A partial library/green fixture cannot
close a complete pre-install gate or authorize a product feature/deployment.
After the owner's merge, verify actual resulting state before recording acceptance.
Use short issue/PR evidence, not a new reporting database/dashboard. Notify the
owner only for a new ready PR or a concrete blocking decision/access request;
do not repeat unchanged waiting messages.
