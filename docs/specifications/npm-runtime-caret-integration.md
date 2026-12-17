# Opt-in stable runtime carets in the locked npm gate

Status: dependent implementation draft, not installation approval. Partial #15.
Primary parent: PR #73, head35d87f5d516ebdffd81e18bd76b5a9d42fc87c09,
branch test/e01-npm-stable-caret. Root base: main9f84c136. Additional prerequisite:
PR #72 security review and its effective required-check verification. Both owner
merges, actual retarget/freshness/current CI and remaining preflight wiring are
required before review readiness. Never merge this child into a parent work head.

## Goal and profile

Use the [bounded stable comparison](npm-stable-caret-matching.md) consistently at
locked nearest edges, fresh registry correlation and verified archive declarations.
An explicit npm_runtime_caret=True / --npm-runtime-caret selects this profile;
the default remains exact-only. Root normal/dev pins stay exact. Only installed
runtime dependency carets with full stable M.m.p syntax are added. Exact installed
requirements retain their previous strict identity semantics. No version is
selected/resolved, no range is converted into a newly chosen pin.

Retain declared raw requirements per locked parent. A selected exact version
must satisfy its nearest requirement; raw selected declaration tuples must then
match canonical registry and archive tuples exactly. Semantically overlapping
but different declarations do not establish the same source binding.

Nonempty optional declarations are unsupported in this profile. Existing
peer/workspace/bundle/override/source/platform/target restrictions remain. No
Cargo behavior changes; Cargo rejects the npm-only flag. Wrong flag types reject.
Every selected direct/transitive version still requires canonical existence,
source, fresh publication age >=48h, integrity, bounded archive checks and frozen
input bindings before offline script-free materialization. Record the selected
profile in evidence. No report/cache reuse or code-execution permission.

## Observable acceptance

| Condition | Required result |
| --- | --- |
| Default profile or root caret with opt-in | Reject before metadata/artifact/native execution |
| Supported installed caret and exact supplied nearest candidate | Check interval without selecting a replacement |
| Nearest candidate outside interval, orphan or unsupported syntax/mode | Reject before registry lookup |
| Registry raw declaration differs, even when both match the candidate | Reject before artifact download |
| Archive raw declaration differs despite correct SRI | Reject before cache/native execution |
| Missing/young transitive evidence, changed inputs or wrong bytes | Reject with no result/native execution |
| Same validated lock installed twice in disposable npm profile | Same verified payload bytes; unchanged inputs; install hooks never execute |
| Root dev and normal roots | Both selected under existing include-dev mode |
| npm-only flag on Cargo, wrong flag type | Reject before lookup/installer |

Tests use synthetic metadata/tarballs in memory and real offline npm only after
the full production gate proves the supplied graph. No external candidate,
Vue artifact, package change, resolver, tool install, product or deployment.
The npm manifest/lock in the repository remains unchanged.

## Verification and delivery

Run unchanged legacy tooling tests, new positive/negative public install-boundary
cases and the actual disposable npm routine locally/CI. Preserve all old range
rejections in the default mode. Red–Green–Refactor; record actual results and
independent review in the draft PR. No Python-only/native-skip green claim.

After owner merge of #72, refresh against current main and wire its security
reader to the same explicit profile before readiness/real candidate admission;
never copy a second security module into this stack. After #73 cleanup, verify
actual retarget to main, child-only diff and no repeated parent changes. Keep the
child draft while either prerequisite or this wiring/verification remains open.

## Current draft evidence

The new public-boundary suite first failed because install_locked did not accept
the explicit profile (28 subcase errors). After core integration, eight new
boundary tests and all193 tooling tests passed without changing legacy tests.
Four actual offline npm materializations passed: normal and root-dev scopes,
each repeated with the same lock. Verified payload bytes, profile evidence,
unchanged originals/locks and nonexecution of install hooks were asserted under
poisoned caller environment. Only generated synthetic tarballs were used.
Current native npm11.19.1; gate code hash in these fixture reports:
1b18882f8bc2f90d0a0dd88c261ed1b3c5b31fcd6df31aba4349cf72847fd726.
These tests do not approve a real Vue package graph, advisory result or compiler
execution. Independent review and actual draft CI remain to be recorded in PR.
