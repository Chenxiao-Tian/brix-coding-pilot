# Grading harness audit - 2026-12-03

Scope: trusted local fixtures for the anytree pilot. No model inference was run.
The unchanged v3 files remain available for historical reproduction.

## Implemented release files

- `reviewer/evaluate_v4.py`
- `reviewer/worker_v4.py`
- `reviewer/rubric_v4.md`

The CLI remains `python -B reviewer/evaluate_v4.py --patch PATCH --output RESULT`.
Exit 0 means B1-B9 PASS with E1-E4 pending; exit 1 means graded FAIL; exit 2
means NOT_GRADED. A PASS retains `composite_score: null`.

## Confirmed changes

1. A submission with only new skipped tests or expected failures was PASS under
   v3. New B9 requires an actually passing test defined or loaded by changed test
   files. Test relevance is still manual E3; skips are not universally banned.
2. Ordinary import logging caused v3 JSON parsing to return NOT_GRADED. The v4
   worker captures output separately and communicates through a result file.
   Printing a PASS-like JSON object cannot turn the tested wrong fixture into a
   passing submission.
3. Candidate syntax/import errors and premature exits have explicit failure
   evidence. Unittest discovery errors remain test failures. Missing/unsupported
   patches and operational execution problems remain NOT_GRADED.
4. Snapshot hashes now cover code, tests, task and provenance. Source mutation
   during validation is detected and fails B9.
5. Revision-4 allowed directories and frozen public tests are checked before
   execution. A post-apply inventory diff checks rename sources too; git's
   `--numstat` destination-only reporting is insufficient for that check.
6. Discovery provenance supports TestCase, FunctionTestCase and doctest with
   load_tests. Duplicate IDs are diagnostic, not an automatic rejection; witness
   IDs are deduplicated. The independent reference audit reproduced and verified
   the doctest acceptance and protected-rename fixes.

## Evidence and reproduction

`protocol_regression_results.json`: 22 / 22 authored controls met their expected
decision, failed gate where applicable, and exit status. This is finite protocol
calibration, not a model pass rate or a proof that no blind spot remains.

`protocol_regression.py` recreates the controls from the supplied base/reference
and runs them. When copied under the review kit, it discovers the ancestor with
`reviewer/evaluate_v4.py`; no absolute workspace path is required.

The controls cover skipped-only tests, expected-failure-only tests, legitimate
skip plus passing regression, import logging, noisy wrong behavior, SystemExit,
process exit, missing imports, failing test import, source mutation, repeated
test IDs, FunctionTestCase, syntax error, missing patch, outside-scope edits,
frozen-public edits, frozen-public rename, outside-scope rename source, doctest,
symlink and traversal inputs.

Include the script, final summary, `results/*.json`, and `fixtures/*.patch`.
Exclude the fixture staging directories containing local temporary Git repos.
The initial diagnostic run is kept outside the final evidence set; its one
expectation mismatch was the classification of unittest-caught SystemExit (B8
test failure, not uncaught submission-validity failure), subsequently corrected.

## Limits

These workers run with the local user's permissions and are **not** a malicious
Python sandbox. No external/model submission should be run on a sensitive host
without a separately validated execution environment. A trivial passing test
can satisfy an execution witness; semantic relevance, complexity, compatibility
and maintainability remain E1-E4 review requirements. B1-B8 behavior is preserved.
