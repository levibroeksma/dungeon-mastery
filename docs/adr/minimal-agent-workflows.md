# ADR pending — One project-owned development workflow

ID: pending
Status: Proposed. Date: 2026-12-16 (UTC). Task: E01-M02-02 / #11.
Specification: [workflow selection](../specifications/e01-m02-02.md).
Owner acceptance remains pending. Parent #47 and additional prerequisite #46
are still proposals; this dependent draft does not claim their human acceptance.

## Context and options

The owner authorizes specification-driven foundation work, meaningful TDD,
minimal checks, parallel/dependent drafts and final human review/merge. External
workflow material offers useful techniques but also competing approval, review
and testing requirements. Availability is not installation/provenance approval.

| Option | Consequence |
| --- | --- |
| Enable both complete workflow families as primary | Overlapping triggers, approval prompts, test/refactor rules and tool expectations |
| Make one external suite mandatory | Ties work to its bundle/provider/revision and imports requirements beyond approved project scope |
| Project-owned primary procedure with optional references | One precedence and handoff path, no external runtime/install requirement; maintain a short procedure and source assessment |

Propose the third option. The [development workflow](../contributing/development-workflow.md)
is the single primary procedure; this ADR records comparison/rationale, not a
second operational workflow. Existing standards and owner decisions remain
canonical. No external skill is automatically enabled by being inspected here.

## Capability matrix

The named instructions below were successfully read through the current skill
catalogue on 2026-12-16 UTC. They were inspected as source material, not invoked
as controlling workflows. Future sessions must verify availability again.

| Capability | Matt Pocock material inspected | Superpowers material inspected | Project selection |
| --- | --- | --- | --- |
| Brainstorm/specification | grilling: decision-tree questions and fact discovery | brainstorming: inspect context, compare approaches and document design | Read existing decisions first; write focused criteria/design; ask only unresolved material questions within owner boundaries |
| TDD | tdd: public behavior seams and small red/green slices | test-driven-development: observe failure, minimal implementation, green refactor | Meaningful Red–Green–Refactor at observable boundaries; concrete assertions for prose/config |
| Debugging | diagnosing-bugs: sharp reproducible loop, hypotheses and cleanup | systematic-debugging: trace root cause, isolate variables, regression | Reproduce exact symptom, test falsifiable explanations, fix source and rerun original case |
| Review | code-review: separate specification and standards axes | requesting-code-review: explicit diff/context for a reviewer | Review both axes and security/cost/scope; delegate independent review where available, record actual reviewer/limits |
| Verification | tdd/code-review evidence around changed seams | verification-before-completion: fresh evidence before claims | Match checks to claims/current head and live base; report failures/omissions; actual CI before readiness |

## Conflicts resolved explicitly

- Matt Pocock tdd moves refactoring to review; Superpowers includes it after
  green. The project's already approved Red–Green–Refactor keeps justified
  refactoring after green, preserving tests, without unrelated redesign.
- Grilling's exhaustive rounds and confirmation, tdd's mandatory seam approval
  and brainstorming's design/plan gates are not new checkpoints for work already
  authorized by the owner/specification. Material ambiguity, access, security,
  cost or scope changes still need the owner's actual decision. Do not reopen
  settled requirements or install follow-on skills merely because a source says so.
- The debugging sources differ on single versus several ranked hypotheses and
  fixed escalation counts. Keep a falsifiable, evidence-driven loop and vary
  one factor at a time; escalate actual uncertainty rather than mechanically
  forcing a question count or hiding repeated failure.
- Mandatory two-subagent reviews, provider-specific paths and every-function
  tests are not universal project requirements. Review observable behavior and
  both spec/standards axes; use parallel reviewers only when available/suitable.
  No reviewer availability or passing test substitutes for owner merge.
- A source's blanket full-suite/repeated-verification rule does not override
  project-scoped meaningful checks. Use fresh appropriate evidence and broaden
  for changed behavior, failures or unresolved concerns; prose assertions do
  not certify runtime tests, and old CI does not prove a new head is green.

## Source, licence and availability record

The following upstream repositories and exact LICENSE texts were read through
GitHub; repository metadata identifies MIT for both. These snapshots are source
assessment evidence, not an approved package/plugin release or installation.

| Upstream | Inspected revision | Licence evidence |
| --- | --- | --- |
| [Matt Pocock skills](https://github.com/mattpocock/skills) | 4cf254eb8ad1036500595515332f8b3030c25cce | [MIT; copyright 2026 Matt Pocock](https://github.com/mattpocock/skills/blob/4cf254eb8ad1036500595515332f8b3030c25cce/LICENSE) |
| [Superpowers](https://github.com/obra/superpowers) | 522986dabe61efd8bee711a6ffe30df679cf6195 | [MIT; copyright 2025 Jesse Vincent](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/LICENSE) |

The current named Matt Pocock/Superpowers catalogue instructions are readable;
this does not attest their publisher binding, exact upstream revision, full
bundle contents, release age, transitive components or every linked executable.
Those remain unverified for installation. No upstream source is vendored/copied
as a skill or made mandatory; the procedure is project-authored guidance.
If substantial third-party material is later copied, retain required copyright
and permission notices and verify its exact source/licence first. Names and
summary comparisons here do not waive licence conditions.

Before any new skill/plugin/tool installation, separately verify authoritative
origin, immutable revision/version, licence, actual availability/compatibility,
publication/48-hour evidence and selected transitives/scripts/permissions under
the [proposed dependency policy](https://github.com/levibroeksma/dungeon-mastery/blob/38db64b9f26e5c1dadab4611097b17f25001b462/docs/supply-chain/dependency-policy.md).
That fixed link intentionally references unmerged parent #46. Network/readable
catalogue access alone is not approval. The current decision needs no install,
framework, provider adapter, package, paid service or executable skill loader.

## Consequences and verification

Agents can perform all five capabilities from the repository alone. External
references may help a specific task after instruction/conflict checks, but never
silently replace the primary procedure or grant access/install/merge permission.
The tradeoff is maintaining the short project procedure and reassessing source
changes when actually proposed, rather than inheriting new suite-wide triggers.

WF-1..5 assertions verify capability coverage, conflict resolution, source/licence
limits, stable links and provider-independent instructions. Source reads are not
execution/integration tests of external workflows. No plugin was installed and
no external bundle is declared validated for universal use. Keep this draft
until #47 and #46 are owner-merged and retarget/freshness/CI are verified.

Open questions: no blocker for the project-owned choice; future bundle/version
attestation and execution compatibility remain unverified until needed.
Supersedes / superseded by: None. Source ID stays pending for main CI.
