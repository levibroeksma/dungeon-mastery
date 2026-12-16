# Worked regression and review log — metadata endpoint binding

Task #13 uses a real foundation boundary from draft #53, not a product feature.
Source revision: [f81bf3e5314f8cfcc370d81ecb4c09496b503e52](https://github.com/levibroeksma/dungeon-mastery/commit/f81bf3e5314f8cfcc370d81ecb4c09496b503e52).
That draft is still dependent on #51/#49/#48/#46 and is not an accepted install gate.
Its [binding specification](https://github.com/levibroeksma/dungeon-mastery/blob/f81bf3e5314f8cfcc370d81ecb4c09496b503e52/docs/specifications/e01-m04-02-binding.md)
requires canonical endpoint, package identity, source and checksum comparison.

## Symptom, hypothesis and replay

Symptom: injected evidence can carry matching package metadata but a foreign
endpoint, or another package's endpoint on the canonical host. Expected result:
`BindingRejected` for both cases. Hypothesis: checking metadata identity/origin
alone misses the endpoint boundary. Observe through the public
`inspect_locked_registry` API, not a private helper or a new test-only API.

This execution reproduced the defect as a **reconstructed negative control**,
not a claim to have rerun the original pre-fix commit. In an automatically removed
temporary directory, copy the five Python sources from the fixed revision:
`dependency_metadata.py`, `dependency_registry.py`, `dependency_locks.py`,
`dependency_binding.py`, and `tests/test_dependency_binding.py`, retaining their
`tooling/` layout. Use `git show <revision>:tooling/<path>` to read immutable bytes.
Remove only the two-line `_require(evidence.registry.endpoint ==
metadata_endpoint(ecosystem, *key), 'Registry metadata endpoint mismatch')`
statement from the temporary binding module; confirm exactly one match first.
Never edit the worktree or published branch for this replay.

Run from the temporary root in both phases (Python `-B` avoids stale bytecode):

```sh
python3 -B -m unittest discover -s tooling/tests -p 'test_dependency_binding.py' -v
```

| Phase | Actual result |
| --- | --- |
| Predicate absent, tests unchanged | Exit 1; 12 tests; two failed subcases in `BindingTests.test_wrong_endpoint_even_with_matching_metadata_identity_rejects`: `BindingRejected not raised` |
| Restore original module bytes from the fixed revision | Exit 0; all 12 tests pass, including both endpoint cases |

Fixtures use synthetic inputs and mocked HTTP; no live registry, download,
installer or resolver. Restore the original bytes before green; never alter
expected exceptions, skip a case or weaken old tests. No refactor was necessary.
The full 88-test tooling run was recorded in #53; this run replayed the relevant
12-test suite, not all 88 again. #53's actual CI links remain in its PR evidence;
that CI does not constitute current-head CI for this documentation PR.

## Coordinator review of the example

| Axis | Concrete evidence and disposition |
| --- | --- |
| Correctness | `tooling/dependency_binding.py` endpoint requirement and unchanged two-case public regression: replay red/green above; addressed at the pinned revision |
| Architecture | Comparison owns evidence binding; transport supplies metadata; no installer or graph-completeness claim; shared contracts retained |
| Duplicates | Binding reuses `dependency_registry.metadata_endpoint` instead of constructing a second endpoint rule; shared age/declaration validators retained |
| Security | Foreign-host and wrong-package same-host evidence rejected; does not establish artifact-byte integrity, independent authenticity or complete graph safety |
| Costs | No new dependencies, network requests, resources or deployment in this replay; package installation remains blocked |
| Scope | Replay/checklist only, no executable repository changes; source #53 remains draft and full #21 remains open |

This table is the coordinator's review, not independent approval. Any actual
separate review of this documentation revision is recorded in its PR, including
availability limits and findings. The owner retains final review and merge.
