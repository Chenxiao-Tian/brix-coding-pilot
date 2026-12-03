# Replaying the local review

From the full kit root, run `python -B reviewer/grade.py` for the unchanged baseline, or `python -B reviewer/grade.py --patch reference/patch_v2.diff --output my-run.json` for the reference. Substitute a candidate-root-relative git-style patch for a new submission. Python 3.10+ and `git` on PATH are required. No package installation or network connection is needed by this grader. To reproduce both partial controls plus the baseline and reference, run `python -B reviewer/controls.py --output-dir replay`. The partials are ablations of the reference diff, not models’ attempts.

The wrapper copies the candidate snapshot into a new temporary directory, applies one patch, starts a fresh isolated-mode Python process and confirms that its imported `anytree` lives in the staged tree. Runs are bounded by a 90-second local reviewer timeout. `status=graded` reports completion of the grading process; inspect `automatic_gate_pass` for candidate success. A patch that cannot be applied, imported, or run yields a grading error and needs adjudication rather than a score. Python isolated mode is not an OS security boundary; this is for trusted review artifacts. For a hosted environment for external submissions, stage network/filesystem separation and unexposed reviewers before use.

The executable has 22 grouped probes. B1/B2 cover chains 63 nodes past the process’s recursion limit (1,063 nodes at the default limit of 1,000). B3 generates 18 branching trees with a fixed seed schedule and compares both orders at six depth settings, 216 combinations. It predicts order with tuples of sibling indices, independent of the reference traversal algorithm, and verifies pruned/filtered callback traces. B4/B5 exercise lazy child access, preserved exceptions, rendering styles, reordered one-pass children, prefixes and continuation. B6 replays 139 examples captured verbatim from the original runtime’s four affected modules. Their groupings retain each upstream docstring’s setup globals. The example source is under the original Apache-2.0 license in `candidate/LICENSE`; original module and qualified symbol are recorded in `upstream_examples.json`. The submitted test suite is reported separately, because submissions may add, remove or change visible tests. The 139 frozen examples are a subset of the upstream project’s coverage.

Read `rubric.md` for the six gates and four editorial questions. Failing any blocker yields 0 on the gated composite. Raw sub-scores stay visible for diagnosis. The reviewer records an editorial award separately for a passing candidate. Source hashes record what was graded; they do not constrain answer style or require matching the reference patch. The candidate’s prompt is the sole input specification. The six groups and weights were frozen before observing either blind submission. See `evidence/` for locally recorded control output and editorial observations.

## Frozen results and subsequent audit

`python -B reviewer/regrade.py` reruns *both* the original grader and the supplemental audit on the original release, the first reference, the two frozen submissions and the corrected reference. `evidence/regrade_summary.json` is the recorded machine-readable outcome. `python -B reviewer/posthoc_probe.py --patch PATCH` runs just the post-submission checks; the zigzag example is a scope diagnostic, not a machine-scored gate. To reproduce the original calibration ablations `controls.py` deliberately uses `reference/patch.diff` (v1).

| Condition | v1 auto | New lookahead check | New callback-error check | v1.1 gate |
|---|---:|---|---|---|
| Original release | 20/70 | fail | pass | fail |
| First reference | 70/70 | fail | pass | fail |
| Blind A | 70/70 | pass | fail | fail |
| Blind B | 70/70 | pass | pass | pass |
| Corrected reference | 70/70 | pass | pass | pass |

The post-hoc checks were added after inspecting both blind patches. V1.1 is retrospective. It must not be described as a pre-registered 1-of-2 outcome or treated as an unbiased estimate of model difficulty. The first reference’s originally positive E1 review was revised after the eager read was reproduced. Detailed notes and scope sensitivity appear in `evidence/editorial_reference.md`, `runs/A/editorial.md` and `runs/B/editorial.md` in the full kit.
