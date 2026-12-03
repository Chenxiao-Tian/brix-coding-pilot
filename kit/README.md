# Brix coding pilot · review package v4

**Task:** `brix-anytree-streaming-001` · **Date:** 2026-12-03 · **Prepared for:** Katherine / Alex · **Contributor:** Chenxiao

This package contains one original engineering task on the fixed anytree 2.13.0 runtime snapshot, a reference patch, reviewer checks, regression evidence, and clearly versioned historical attempts. It is ready for a technical sample review. Target-model difficulty and customer acceptance remain uncalibrated/pending.

## Start here

From the extracted `brix_review_v4` directory, with Python 3.12 and Git installed:

```bash
python3 -B review.py --output-dir ../brix_review_results
```

Use a new or empty output directory. The command verifies the package manifest, replays the historical patch controls with v4, runs 22 evaluator protocol controls, checks the reference and alternative solution, demonstrates sibling read-ahead, and verifies bundled provenance. It does not install dependencies or need network access. A successful replay means the expected PASS, FAIL and NOT_GRADED results were reproduced; it does not mean every submitted patch passed.

To reproduce all 163 cases in the separately pinned upstream regression suite, Graphviz's `dot` command must also be on PATH (measured: Graphviz 2.42.4). Upstream skips its image-generation test when `dot` is absent; pytest success with that skip is not the recorded 163/163 run. Use a disposable Python environment with the listed test dependencies, then run:

```bash
dot -V
python3 -m venv ../brix_review_env
../brix_review_env/bin/python -m pip install -r upstream_audit/test-requirements.txt
../brix_review_env/bin/python -B review.py --full-upstream --output-dir ../brix_review_results_full
```

Dependency installation may require network access. The subsequent review runs locally. The measured environment was Linux, Python 3.12.16; the task permits Python 3.10+, but no full cross-version matrix is claimed.

## What the task measures

Repair deep preorder/postorder traversal, dependent search APIs and text rendering without increasing the process recursion limit. Preserve node identity, order, depth conventions, filtering versus pruning, custom renderer transforms and meaningful exception behavior. Support one-shot child streams without default breadth-sized prefetch. The traversal's own retained bookkeeping must be O(h) in active depth, excluding input storage, caller transforms and produced output.

The task statement makes observable behavior public. A correct implementation may differ from the supplied reference. `childiter=list` and omitted `childiter` have the same streaming convention in this integration; explicitly supplied wrappers and sorting functions still execute normally. Historical materialization and batched postorder callback timing are not promised unchanged. See `candidate/TASK.md` and the compatibility review.

## Why the sample is useful

Historical submission C passes its 19 submitted tests and the separately replayed upstream suite. Yet on a 128-sibling lazy stream it reads all 128 siblings before yielding the first child. The reference reads two, using one sibling of lookahead. The B7 check catches this observable requirement. This is a concrete example of why passing a conventional regression suite is insufficient for this integration.

## Evidence map

| Question | Where to inspect |
|---|---|
| What does the solver receive? | `candidate/TASK.md`, `candidate/tests/test_public.py`, source and provenance |
| What is the reference patch? | `reference/patch_v2.diff` — unchanged historical reference v2, included in release v4 |
| What is graded? | `reviewer/rubric_v4.md` and referenced `rubric_v3.md`; executable evaluator and worker |
| Does the reference work? | `evidence/current/replay/` for the recorded prepackage replay; `evidence/current/upstream.json` for the complete upstream run |
| Can alternatives work? | Historical B and reference v2 each passed 15 additional checks; `evidence/audits/reference/` |
| Were evaluator mistakes tested? | `validation/grader_protocol/` and final replay's protocol results; 22 authored controls |
| Is the source authentic? | `evidence/audits/contract/official_release_check.json`, original wheel and offline verifier |
| What requires judgment? | `docs/current/REVIEW_DECISIONS_CN.md`, `reviewer/MANUAL_REVIEW_v4.md` |
| Was the delivered ZIP tested after extraction? | `Brix_Verification_v4.json`, supplied beside the ZIPs in the delivery bundle; includes the exact archive hashes and complete final summary |
| What changed? | `CHANGELOG_v4.md`; old task and manifest under `history/` |
| What is needed for formal difficulty calibration? | `MODEL_RUN_PROTOCOL.md` |

The reference's submitted suite contains nine tests: two frozen public reproductions plus seven new regression tests. Transferring the seven new tests to the original runtime produces five target-related failures and two compatibility passes. This is evidence of relevant tests, not a requirement that every new test must fail before the fix.

The complete upstream replay comprises **163 pytest cases, 720 source doctest examples and 160 documentation doctest examples**, counted separately. Original, reference v2 and historical C all pass those checks. No combined “1,043 test cases” count is used.

## Interpreting outcomes

The v4 evaluator returns exit 0 for automatic PASS, exit 1 for graded FAIL, and exit 2 for NOT_GRADED. Automatic PASS leaves E1–E4 manual review pending and the composite score null. Missing or unsupported inputs, evaluator operational timeouts and infrastructure failures must not be interpreted as model failures. The old score out of 70 is a legacy diagnostic only.

An individual trusted patch can be evaluated with:

```bash
python3 -B reviewer/evaluate_v4.py --patch reference/patch_v2.diff --output ../reference_result.json
```

The local evaluator runs Python with the host user's permissions. Fresh processes, input checks and result files are not an arbitrary-code security sandbox. Bundled reference/control fixtures may be replayed locally; external/model-generated code needs a separately validated isolated runner. No container execution or current target-model pass rate is claimed in this release.

## Separation and history

`Brix_Candidate_v4.zip` contains only the solver-facing source, task, provenance and public reproductions. It contains no reference patch, private checks, historical submissions or grading results. The larger Review package contains all reviewer materials; do not mount it in a blind solver's environment.

Original v3 patches, score records and trial freeze records are retained. Historical C was produced before this review in a shared filesystem, so it is not a rigorously isolated blind model trial. Replaying historical artifacts under v4 is explicitly retrospective. Files historically named `fresh_C` retain that old name for traceability; “fresh” is not a claim about this release.

## Source and intended decision

The 33 runtime source files plus upstream LICENSE and METADATA match the official anytree 2.13.0 wheel byte for byte. All 37 hashed wheel RECORD entries match. The upstream Apache-2.0 license remains attached. The task and verifier are pilot-specific work; this is not an official FrontierCode task, an upstream-maintainer review or a Brix/Google acceptance decision.

The immediate decision for Alex is whether the task, observable contract and acceptance evidence suit the current sample batch. If they do, the next step is to confirm the receiving schema and formal model-run configuration. The prepared calibration protocol records those decisions without filling unknowns with invented results.
