# Local acceptance protocol 4.0 - 2026-12-03

This version retains the actual B1-B8 behavioral criteria in `rubric_v3.md`.
The original v3 evaluator, reference patches, historical attempts, freeze records
and scores are preserved. Applying v4 to historical attempts is retrospective
re-evaluation, not a replacement for their originally frozen endpoints.

This is an original engineering pilot informed by public FrontierCode methods.
It is not an official FrontierCode score, a model-difficulty estimate, upstream
maintainer signoff, or Brix/Google acceptance.

## Execution and artifact validity

`evaluate_v4.py` stages the fixed candidate snapshot in a fresh temporary
directory. It verifies patch paths before applying a patch and does not invoke
repository hooks. Unsafe traversal, `.git` modification, symlink/gitlink entries
and non-applicable patches are unsupported inputs and return NOT_GRADED. The
revision-4 task explicitly limits edits to `anytree/` and `tests/` and freezes
`tests/test_public.py`; violating these published submission boundaries also
returns NOT_GRADED before candidate execution. Ordinary adjacent-module changes
inside the permitted trees remain eligible for E2 review; there is no four-file
whitelist. Historical v3 did not impose this prospective packaging boundary.

The full candidate snapshot (including tests, TASK and provenance) and the
submitted snapshot are hashed, as are the active rubric and verifier components.
The source hash after validation must agree with the source staged before it:
validation assesses one submitted artifact, not a program that rewrites the
artifact between checks. Non-source temporary test outputs are not prohibited.

Every import/check/suite worker is a fresh Python process. Ordinary candidate
stdout/stderr is captured separately from the worker's structured result file;
printed JSON is not accepted as a verdict. Submissions are still Python programs
running with the local user's permissions. **This is not a security sandbox.**
Only trusted patches and supplied audit fixtures may be run locally. Filesystem
and network isolation for external or model-produced code requires a separately
validated execution environment; this package does not claim to provide one.

## Automatic gates

| ID | Criterion | Change from v3 |
|---|---|---|
| B1-B6 | Deep operations, observable task semantics, renderer compatibility and 139 frozen source examples. | The original `checks.py` is unchanged. |
| B7 | Lazy sibling access and callback/accessor exception probes. | The original 17 `probes_v3.py` probes are unchanged. |
| B8 | Frozen public reproductions pass; changed regression files exist and the submitted suite passes. | Same logical criterion as v3. |
| B9 | At least one test defined or loaded by a changed test file actually executes successfully; discovery reports no errors; staged Python source is unchanged after validation. | New v4 artifact/test-execution integrity gate. |

B9 addresses the previously observable case where two unchanged public tests
passed and the only new tests were skipped or expected failures. Such a suite can
be `unittest.wasSuccessful()` without executing any successful changed-file
test. Skipped and expected-failure tests remain explicitly reported and do not
serve as that execution witness. Legitimate skips are permitted when an executed
passing test from the changed files exists. There is no blanket no-skips rule.
Discovery origin is recorded alongside the test definition location, so
`load_tests`, `FunctionTestCase` and `doctest.DocTestCase` are eligible without
requiring a particular TestCase subclass or test-authoring style.

The witness is intentionally limited: editing a comment in a file containing a
passing test can still satisfy it. Repeated test IDs are reported and witnesses
are deduplicated, but valid repeated execution is not automatically rejected.
Actual regression relevance and meaningful
coverage are **not** inferred from test counts, filenames or this gate; E3 must
inspect the diff, target-defect failure and compatibility checks. Editing an
existing test is allowed and does not require inventing a new test ID.

Valid alternative implementations remain acceptable. Complexity is assessed by
E1; finite streaming probes are witnesses, not asymptotic proofs. Custom caller-
requested reordering/materialization must be distinguished from default
renderer prefetch in the task-contract review. Root stop/StopIteration retains
its v3 unscored diagnostic status. See `rubric_v3.md` for all behavior boundaries.

## Result states and exit codes

| State | Exit | Interpretation |
|---|---:|---|
| PASS | 0 | All B1-B9 pass; E1-E4 remain pending and composite score is null. |
| FAIL | 1 | A completed gate failure, candidate syntax/import failure, or abnormal candidate exit. Composite is zero. |
| NOT_GRADED | 2 | Missing/unsupported/unapplied input, worker infrastructure error, termination by signal, or evaluator operational timeout. No model-failure inference. |

A normal Python `SystemExit` escaping candidate execution is recorded as a
candidate error. Premature process exit without a completed result protocol is
not interpreted as success. A signal/timeout may reflect the execution platform
and is retained as NOT_GRADED rather than silently counted as model failure.

The legacy score out of 70 is diagnostic only. No arithmetic combines it into a
final score while E1-E4 are pending. AI-assisted review is labeled separately.

## Manual review remains required

E1: inspect active-path storage and iterator/prefix lifetimes.

E2: inspect public compatibility, justified adjacent changes and scope.

E3: inspect newly submitted tests, target-defect failures on the original
snapshot, compatibility cases, skipped/expected failures and edited original IDs.

E4: inspect readable state transitions, exceptional paths and maintainability.

The baseline test-transfer report excludes original public IDs and is diagnostic.
A transferred test failing to import a newly introduced helper is not by itself
evidence of catching the original defect. Different outputs and errors require
their actual cause to be reviewed.
