# Findings and lightweight experiment evaluation

Task/specification: [E01-M02-05](../specifications/e01-m02-05.md), proposed for
owner acceptance. Follow the [review procedure](review-procedure.md) for in-scope
findings and the [GitHub lifecycle](github-workflow.md) for identity/publication.
This guide handles out-of-scope bugs, duplication, debt and architecture drift;
recording a finding never authorizes its fix. No dashboard or collector is needed.

## Triage and deduplicate before publication

1. Separate observations from hypotheses. Record sanitized symptom, expected
   behavior/source criterion, pinned file/revision and minimal reproduction or
   concrete document assertion. State impact and what remains unproven.
2. Classify sensitivity before copying any evidence. For a potentially sensitive
   security issue, stop public publication: no exploit details, secrets, customer
   content or identifying data in issue/PR/log/metric/notification. Use an already
   owner-approved private channel/advisory only when available and authorized.
   Otherwise keep minimal safe local notes outside Git and ask the owner privately
   for the reporting route, without disclosing details. Do not create resources,
   send separate messages or assume private advisory permission.
3. For shareable findings, search existing open AND closed issues and PRs in this
   repository, including relevant code paths, symptom synonyms and known task
   links. Read candidate bodies/diffs, not titles alone. Record query terms,
   coverage and candidate links; a missing/failed/partial search is not no match.
4. If the same underlying problem exists, reuse its link/disposition instead of
   creating a duplicate. Check a closed result's resolution and revision before
   declaring recurrence; record genuinely new evidence without reopening/fixing
   unrelated work automatically. Recheck immediately before creation to reduce
   parallel races; if a duplicate is later found, coordinate consolidation and
   preserve evidence, never silently delete another agent's work.
5. Only with adequate deduplication and the exact verified project identity/access,
   create a small finding via the [template](../../.github/ISSUE_TEMPLATE/finding.md).
   Use existing labels/milestone where actually applicable; GitHub assigns the
   issue number. Link from the originating task/PR, state proposed priority and
   required decision, and leave the fix unimplemented. No manual global counter.

Wrong/missing/unverifiable credentials block ALL GitHub/project mutations without
fallback or account switching. A failed search or write yields a **local draft**,
not an invented issue URL. Store only sanitized non-sensitive concept text outside
the repository in the task workspace; do not commit it or an unavailable issue
claim. If local confidentiality cannot be established, retain no sensitive detail.
Record draft status and the failed operation, never tokens. Reverify identity,
repeat deduplication and review content before a later authorized publication.
This local concept fallback does not authorize tracked edits with failed identity.

[Trial cases](../examples/finding-trial.md) exercise duplicate, new, no-access,
search-failure and sensitive dispositions without contacting a service.

## Minimal evaluation record

Use short task/PR evidence and simple aggregate notes. For each evaluation window,
record its UTC cutoff, task scope, inclusion/exclusion rule and evidence revision.
Count bounded tasks once across replacement/stacked PRs, not commits or agent runs.
Use existing task/PR IDs, outcome categories, counts and durations only; do not
copy reviewer names, handles, email, free-form private comments, secrets or user
content into evaluation records. Public source links remain in task/PR evidence;
aggregate notes need only task references. Do not store personal or secret data. This is process evaluation, not person
ranking. Unobserved outcomes remain unknown, not zero or accepted.

| Metric | Operational definition |
| --- | --- |
| First-pass acceptance | Numerator: tasks explicitly accepted by the human owner at their first substantive review with no required correction. Denominator: tasks with an observed first substantive human review in the window, including requests for changes. Pending/unknown reviews excluded and counted separately; zero denominator means N/A. Same GitHub account, green CI or agent sign-off alone cannot establish a human decision. |
| Human corrections | Count distinct required correction items in observed human reviews of those tasks; count repeated reminders once. Separate optional suggestions and scope changes. Report tasks with corrections / reviewed tasks plus item count; unavailable correction classification is unknown. |
| Regressions | Count confirmed distinct defects introduced by an accepted task against previously passing specified behavior, attributable by reproduction/revision evidence. Dedupe repeated reports; do not count a pre-existing defect or failed draft check. Report observed count, affected accepted-task count and observation cutoff/window; absence of reports is not proof of zero regressions. |
| Lead time | Per task: elapsed UTC duration from first scoped implementation start recorded in task evidence to owner's verified merge accepting that bounded task. Include draft/dependency/review waiting; do not reset on replacement PR. Missing endpoint, reversed clocks or unaccepted task means unknown/pending, not zero. Report sample count and median completed duration; incomplete/unknown count separately. |

Evaluate observed reviewed tasks and completed accepted tasks as separate cohorts
where required; give both denominators. Do not infer owner acceptance from author
identity or a merge without evidence of what was accepted. Record a changed scope
as a changed cohort definition, not silently better first-pass performance.
Review outcomes qualitatively before proposing process changes; no speculative
thresholds, ranking or automatic policy changes. The [synthetic example](../examples/finding-trial.md)
shows calculations; it does not report project performance.
