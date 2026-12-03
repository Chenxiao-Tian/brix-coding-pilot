# Release 4.0 · 2026-12-03

## Retained

- Fixed original anytree 2.13.0 runtime bytes and Apache-2.0 license.
- Reference patch v2, original v1 reference and historical A/B/C patches.
- Frozen v3 checks, rubric, trial records and historical outcomes.
- The difference between automatic acceptance gates and E1–E4 judgment.

## Clarified prospectively

- Published one-shot adapter, depth/prune/access and callback constraints in the task, rather than relying on private criteria.
- Defined omitted and builtin-list `childiter` as streaming; custom wrappers and sorting still execute normally. This is an intentional task-specific materialization-timing change.
- Clarified that postorder stop calls may occur on demand instead of in the old eager batch.
- Restricted submission edits to `anytree/` and `tests/`, preserving the supplied public reproductions. This restriction is v4, not retroactively attributed to old solvers.
- Scoped O(h) to retained traversal bookkeeping, including one sibling of render lookahead per active level. Caller data, transforms and output storage are accounted separately.

## Evaluator repairs supported by reproductions

- B9 requires an actually executed passing test from changed test code and unchanged staged Python source after evaluation. E3 still checks test relevance.
- Ordinary stdout/stderr no longer corrupts the structured result protocol; candidate-printed JSON does not decide the result.
- Candidate import/syntax/exit errors and unsupported inputs receive explicit states and exit codes.
- Actual post-apply inventory catches protected files removed through renames.
- unittest load_tests, FunctionTestCase and doctest are accepted; legitimate skips and repeated IDs are not blanket failures.

22 authored protocol controls matched the expected decision, gate and exit code. Two newly discovered v4 issues—doctest origin detection and protected rename handling—were independently reproduced, fixed and rechecked. Before/after evidence is retained.

## Evidence strengthened

- Official PyPI wheel downloaded without executing its contents; published digest, all hashed RECORD entries, 33 runtime files, license and metadata verified.
- Source-module version 2.12.1 versus distribution version 2.13.0 confirmed in the official wheel; neither silently rewritten.
- Complete upstream regression replay repeated under Python 3.12.16.
- Reference and historical B each passed 15 additional targeted checks with code-level complexity analysis.
- New review.py provides a default standard-library review and optional full upstream replay; results go to a fresh directory.
- New Chinese overview, English sample card, separate solver package and machine-readable metadata.

## Limits preserved

No new blind target-model attempts, measured pass rate, API cost, container run, upstream-maintainer approval or customer acceptance is asserted. The local process-based harness is not a hostile-code sandbox. Historical fixtures provide verifier evidence, not a statistical estimate of task difficulty.
