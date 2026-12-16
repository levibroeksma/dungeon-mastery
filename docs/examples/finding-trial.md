# Synthetic finding and evaluation trial

For [#14](../specifications/e01-m02-05.md), apply the
[procedure](../contributing/findings.md) to the following **synthetic** inputs.
No real defect, issue, private advisory, failed credential or owner decision is
claimed. No API write, real secret, package or resource is used in these cases.
Descriptive scenario labels are local labels, not global identifiers.

## Finding dry run

| Scenario | Supplied evidence | Expected disposition |
| --- | --- | --- |
| duplicate | Complete open/closed issue/PR search finds an existing candidate whose body and source criterion match the same defect | Reuse candidate reference; zero new issues; preserve originating task evidence |
| distinct | Complete search and immediate recheck have no matching cause; safe symptom, pinned revision, expected/actual assertion and impact supplied; identity/access verified | Prepare template for one finding; no fix. In this simulation no real issue is created |
| no-access | Same safe observation but credentials/permission verification fails | Zero writes, no issue URL; sanitized local draft outside Git; no account fallback; reverify and deduplicate before retry |
| search-failure | Search unavailable or only partial, even if write access exists | Zero creates; local draft records missing coverage; never treat unavailable results as no match |
| sensitive | Potential security exposure; details replaced by a harmless category marker | Zero public issues/comments/metrics with details; approved private route or minimal safe local note and owner route request |

Walk the procedure in order: sensitivity is assessed before searching/copying
potentially unsafe evidence; shareable cases require both deduplication and
identity/access. For the distinct case, a safe concept contains category “bug”,
source “synthetic fixture”, expected “reject invalid input”, actual “accepted”,
impact “wrong result”, search “complete, no same cause” and disposition “investigate,
no fix”. It has no fabricated GitHub number/URL. A denied publication retains that
concept only; a later retry must repeat all verification and search steps.
These are manual policy simulations with concrete assertions, not an implemented
permission gate or automated issue classifier.

## Evaluation arithmetic

Synthetic window ends 2026-12-04T00:00:00Z. Three bounded tasks, no names or
personal identifiers. Repeated reminders refer to the same correction item.

| Case | Observed first human review | Required corrections | Accepted and lead time | Confirmed attributable regressions |
| --- | --- | --- | --- | --- |
| accepted-first | Accepted without correction | 0 | Start 2026-12-01T00:00:00Z; verified accepting merge 2026-12-01T02:00:00Z: 2 h | One reproduced distinct defect; repeat report deduped |
| accepted-after-correction | Required correction | 1 item, repeated reminder counted once | Start 2026-12-01T00:00:00Z; verified accepting merge 2026-12-01T06:00:00Z: 6 h | No confirmed finding observed through cutoff; not proof of zero defects |
| pending | No observed human review | Unknown | Not accepted; pending duration, excluded from completed median | Attribution unknown |

Results: first-pass acceptance 1/2 = 50%; one pending/unknown review excluded.
Human corrections: 1/2 reviewed tasks, one distinct required item. Confirmed
regressions: one observed defect affecting 1/2 accepted tasks through the cutoff;
no claim of complete detection. Completed lead time: median of 2 h and 6 h = 4 h,
sample size 2; one pending task excluded. If no observed reviews or completed
samples exist, the corresponding rate/median is **N/A**, not 0. Missing or reversed
UTC timestamps remain unknown and never produce a negative/zero duration.

The trial's expected dispositions and arithmetic are checked during document
verification. It proves consistency of the written examples, not live access,
search coverage, real performance, private reporting availability or acceptance.
