# Independent v4 grader review - 2026-12-03

Scope: evaluator result/status logic, fresh snapshots and evidence, path boundaries, and test execution witnesses. Trusted local fixtures only; no security-sandbox claim.

## Finding 1 - legitimate doctest tests rejected (fixed)

A valid submission using unittest load_tests with doctest.DocTestSuite passed B1-B8 and all three submitted test cases. Its new doctest captured the baseline deep-traversal RecursionError and included shallow-order compatibility checks. The initial worker resolved the definition to unittest/doctest standard-library runTest, so the changed-file execution witness was empty and B9 returned FAIL.

Reproduction: valid_doctest.patch.
Before-fix evidence: valid_doctest_result.json.
After-fix evidence: valid_doctest_after_fix.json (PASS B1-B9).
The revised worker records doctest source and discovery origin, allowing this legitimate test style while preserving the distinction from semantic E3 review.

## Finding 2 - protected rename source omitted by numstat (fixed)

For a pure rename of tests/test_public.py to tests/test_renamed.py, git apply --numstat -z reports only the destination. The initial preflight accepted this patch, missing the frozen source path. This differs from assuming a git diff rename record with both paths.

Reproduction: public_rename.patch.
The revised evaluator checks the actual before/after inventory including removed paths before execution.
After-fix evidence: public_rename_after_fix.json reports NOT_GRADED at staged_submission_boundary, with zero worker executions.

## Remaining boundaries

No additional concrete status/correctness defect was identified in this review. Worker timeouts and signals deliberately remain NOT_GRADED; they are operational limits, not measured model failures. New process boundaries, output capture and fixed-path checks do not provide a hostile-Python security sandbox. The successful changed-file test witness is limited execution evidence; E3 must still judge whether a regression test is meaningful. Automatic PASS retains pending manual review and no final composite score.
