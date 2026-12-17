# Locked Vue compiler materialization

Status: implemented with local proof; CI and owner review pending. Partial
[#15](https://github.com/levibroeksma/dungeon-mastery/issues/15).

## Goal and scope

Establish the concrete compiler graph needed before a Vue check route can load
package code. Pin `@vue/compiler-sfc` 3.5.47 and TypeScript 6.0.3 as tool-only dev
roots. Preserve the existing standalone TypeScript compiler bindings and exact
installation profile. No application manifests, components or product features.

Prerequisites #71–#74 were human-merged; this branch starts at main
225ae9144de8cff38d30dfe6f8209152912ab22b. Use the accepted stable-runtime-caret
profile for selected publisher runtime declarations, with exact root pins.
This step permits script-free dependency materialization only. Parsing,
compilation, template typing, plugins and application execution require later
specified and verified integration; this is not full #15 acceptance.

## Acceptance criteria

| Condition | Observable result |
| --- | --- |
| Changed/missing/linked compiler inputs | Literal binding check rejects before metadata or native installation |
| Unchanged concrete graph | Fresh complete source/age ≥48h/advisory/hook review precedes package acquisition; accepted gate checks every archive and embedded declaration before offline npm |
| Unavailable security proof or gate failure | Stop without a cached-report fallback or package code execution |
| Two successful runs on unchanged inputs | Identical manifest, lock and installed package bytes; reports retain fresh times and exact artifact identities |
| Repository contains both toolchains | Whole-repository preflight uses explicit runtime-caret support; fixed TypeScript root pins and its installation profile remain exact |
| Bootstrap structural check | Admit only the two literal-bound tool-only manifest pairs; reject other persistent package setup |
| Local and CI | Run the same Vue materialization entry point and repeated-byte proof; never load the compiler, execute hooks or link bins |

Use a shared bounded binding checker for the two toolchains. It checks regular
files and literal expected SHA-256 values; it never calculates new expected
bindings or grants install permission. The Vue entry point performs fresh
whole-repository security review and the existing full materializer on every
call. It does not accept a replacement project/profile or saved approval.

## Verification plan and limits

Write failing boundary tests first. Cover input drift, symlinks, missing proof,
repeat calls and explicit profile selection. Re-run existing TypeScript and
security boundaries. Before any real artifact fetch, record the complete exact
candidate closure, canonical source identity, integrity, real publication/check
times, execution capabilities, licences, engines and advisory observations.
Then materialize twice through the production route in disposable workspaces.
Record actual commands, hashes, CI and review below. Retain all existing negative
archive, graph, age and integrity regressions; no resolver/package-manager dry-run
is used to establish the candidate graph.

No new runtime infrastructure, deployment, paid resource, data or migration.
Native npm is preinstalled. Its scripts and bin links remain disabled. The
result is not an untrusted-code sandbox or authorization to execute the compiler.
Human review/merge remains pending. Candidate and execution evidence follows
in the review record; missing evidence blocks the affected boundary.

The [candidate/evidence record](../supply-chain/vue-compiler-evidence.md) supplies
exact versions, immutable source references, times, findings and actual results.
