# Acceptance protocol 3.0 - 2026-12-01

This is the local Brix discussion pilot, inspired by Cognition's public
FrontierCode methodology. It is not an official FrontierCode task, score,
maintainer endorsement, or calibrated estimate of model difficulty.

The candidate's original TASK.md and source snapshot remain unchanged.
The original `rubric.md`, `checks.py`, and historical scores are retained.
V3 is a retrospective verifier improvement for historical submissions A/B
and the reference solutions. The fresh trial C sees only the original
candidate bundle. Its prospective endpoint is the pre-frozen v1 + v1.1
protocol in `validation/trial_C_freeze.json`; its v3 result is supplemental.

## Automatic decision

The artifact must compile and expose the supplied public imports, then all
B1-B8 must pass. Deterministic candidate syntax/import errors are graded FAIL
under `submission_validity`, not silently omitted as environment failures.
The CLI exits 0 for PASS, 1 for a completed FAIL, and 2
for NOT_GRADED (for example a missing/unapplied patch or runner failure). A PASS
means ready for manual review, not accepted by an upstream maintainer.

| ID | Contract | Evidence available to solver | Machine evidence |
|---|---|---|---|
| B1 | Deep preorder, postorder and search work without changing the process recursion limit. | TASK first and third paragraphs; existing public APIs. | Frozen deep-chain/search checks. |
| B2 | Deep rendering and by_attr work with correct prefixes, fill and multiline values. | TASK first and third paragraphs; render.py public examples. | Frozen render/attribute checks. |
| B3 | Ordering, filtering vs pruning, depth and callback counts stay consistent with the task. | TASK second and third paragraphs; existing traversal code and examples. | Independent path-order oracle; callback counts and filter traces. |
| B4 | Pruned/cutoff/unopened subtrees remain untouched; ordinary callback failures propagate. | TASK lazy adapter requirement; existing exception behavior. | Guarded children, early consumption, ValueError probes. |
| B5 | Renderer styles, reordered one-shot children and depth conventions work. | TASK public-API compatibility; render.py examples and childiter parameter. | Frozen renderer checks. |
| B6 | The 139 frozen examples from four relevant original modules still pass. | Original source docstrings supplied to solver. | Immutable examples outside the submitted tree. |
| B7 | Lazy sibling streams and callback/accessor exceptions behave correctly. | TASK streaming and active-path requirement; source exception boundaries; Python PEP 479. | 17 additional probes: DFS streaming, filter/descendant-stop StopIteration, children/childiter ValueError, bounded render lookahead. |
| B8 | Frozen public reproductions and the submitted suite pass; the test area contains changes. Actual regression coverage requires E3 review. | TASK explicitly requests runnable regression tests and gives the unittest command. | Frozen public suite (2 cases); independent submitted-suite process; changed tests detected. |

B8 does not require a particular test filename, helper, assertion style or
new test ID. Editing an existing test is allowed. An empty or entirely
unchanged test submission does not fulfill the explicit request to include
regressions. A text change in the test area can be a comment or helper edit;
it is not by itself evidence of a new test. Passing a suite alone, or skipping
its new tests, does not establish test quality. Counts of skipped and expected
failures are explicitly recorded; E3 must verify meaningful executed coverage.

### Boundaries that prevent unfair grading

- Accept any implementation satisfying the observable contract. No reference
  diff matching, private-function-name check, or exact production file list.
- The renderer may read **at most** one sibling ahead. The test does not
  require exactly two successful reads; correct prefixes and complete output
  are checked too. The baseline `_is_last` explains the lookahead allowance.
- The DFS streaming probe rejects exhaustion of a 128-item lazy sequence
  before the first child. This is a targeted witness of eager materialization,
  not a proof of asymptotic memory usage; manual E1 remains necessary.
- Descendant stop and filter callbacks run inside generators. Escaping
  StopIteration therefore raises RuntimeError with the original cause. Root
  stop is initialized outside that generator in the original implementation;
  its unusual behavior is a diagnostic only, not a uniform exception gate.
- A reasonable adjacent-module change is not automatically out of scope.
  Review the causal need, compatibility evidence and avoidable risk.

## Manual review - required before a final acceptance claim

The legacy automatic score out of 70 is retained as a diagnostic. When any
v3 gate fails the composite is 0. On automatic PASS, the composite is null
until E1-E4 have been reviewed with concrete evidence. If completed, the
local weighted score remains 70 plus the awarded editorial points; no
probability or commercial benchmark meaning is attached to it.

| ID | Legacy weight | Review evidence required |
|---|---:|---|
| E1 | 8 | Explain why retained traversal bookkeeping follows the active path. Exclude caller collections, permitted lookahead and unavoidable output; inspect stack elements and iterator lifetime. |
| E2 | 7 | Show preserved public interfaces, justify adjacent changes and identify remaining regression risks. No automatic penalty from a file count alone. |
| E3 | 8 | Inspect actual submitted tests. Require a defect-reproducing test and a compatibility case. Run new tests against the unmodified code; match failures to the intended defect. Syntax/import errors and unrelated failures are not valid defect detection. |
| E4 | 7 | Review readable stack transitions, postorder exit and indentation logic. Explain why cleanup and exception boundaries are correct. |

`new_test_transfer_to_original` excludes the two original public IDs, which
already fail without a fix. It is evidence for E3, not an automatic reward.
Tests edited under an existing public ID require diff inspection. New tests
that only fail because a new private helper is absent need manual assessment.

The release records AI-assisted review separately. External maintainer signoff,
cross-model repeated trials and customer acceptance are still pending.
