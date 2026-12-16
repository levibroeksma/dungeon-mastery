# Writing agent-facing instructions

Use this guide when editing an AGENTS.md, a skill or a document that instructs
an agent. It governs wording and organization, not task authorization. Root
[AGENTS](../../AGENTS.md), current owner decisions and the
[development workflow](development-workflow.md) remain authoritative.

## Edit for a decision the agent must make

1. Identify the reader's task and applicable path. Keep universal controls in
   root; put local rules in the existing affected scope. Link specialist material
   with an explicit condition: “When changing data access, read the data ADR.”
2. State the actor, action and condition directly. Use short imperative sentences
   for actions. Use one action per ordered step when order matters. Keep necessary
   conditions and exceptions beside the rule; preserve their exact meaning.
3. Use one term for one concept. Prefer precise existing project vocabulary over
   synonyms, metaphors or compressed labels such as “safe” or “tight”. Keep exact
   commands, identifiers and measurable conditions when correctness needs them.
4. State what completes a step: an observed result, checked artifact or explicit
   unresolved limit. “All required current-head checks passed” is testable;
   “verify thoroughly” is not. A proposed check is not an executed check.
5. Keep each operational rule in its canonical source. Remove duplicated rationale
   and stale status from active instructions. Link current rules instead of
   copying their full history. Preserve decision history in its existing source.
6. Prefer the desired action for routine guidance. Retain explicit safety
   prohibitions and stop conditions. Never delete identity, merge, scope or
   installation controls merely because they appear obvious or use negation.
7. Review the edited text against its source: conditions, exceptions, precedence
   and obligations must survive. Brevity is useful only while the meaning remains
   clear. Word/line counts are observations, not acceptance thresholds.

## Examples

| Weak instruction | Clear instruction |
| --- | --- |
| Use the context guide for selection/handoffs. | When selecting task context or preparing a handoff, read the context guide. |
| Keep the change safe. | Before publication, verify the live target, scoped diff and current-head CI using the branch procedure. |
| Do not load irrelevant rules. | Read root and ancestor AGENTS files for owned paths. Read both chains for a cross-scope change. |

These examples illustrate wording; the linked canonical procedures supply the
full safeguards. They do not replace the identity gate or branch lifecycle.

## Check the result

For documents/configuration, check required conditions, local links, instruction
scope and the changed-file boundary. For consequential routing or safeguard
wording, use fresh-context dry runs with task inputs and expected decisions
recorded separately. Start each agent without inherited conversation history;
let it choose relevant documents. Record files actually read, decision, omissions
and the reviewed snapshot. Keep scenario agents read-only and use synthetic
failure/PR states. Inspect answers; a file-exists assertion alone is insufficient.

A successful sample shows the instructions can be followed in that context.
It does not prove a vendor's automatic loader, runtime enforcement, deterministic
compliance or improvement over a baseline. Repeat after relevant wording changes;
record failures and fix material ambiguity before claiming success.

## Reference and limits

Editorial inspiration: Matt Pocock's
[writing-for-agents](https://github.com/mattpocock/skills/blob/0cf239c83ccd814b53e8d526dd7bef0e9a49aca3/skills/productivity/writing-for-agents/SKILL.md).
This project uses conditional links, progressive disclosure, co-location and
observable completion criteria. It does not import the whole suite, its workflow
or its stronger claims about negation/model behavior. No ASD-STE100 compliance
or empirical performance improvement is claimed. No skill or package is installed.
