# Reviewer entry point · protocol 4.0

Start at the kit root README.md and review.py. The current evaluator is evaluate_v4.py, with worker_v4.py and rubric_v4.md. B1–B8 refer to preserved v3 behavior; B9 adds versioned test/artifact integrity. MANUAL_REVIEW_v4.md is the current unsigned E1–E4 form.

The older evaluate_v3.py, grade.py, rubric.md, rubric_v3.md and their evidence remain for history and replay. They are not alternate current acceptance endpoints. The older README is preserved under history/.

Only trusted bundled fixtures are suitable for this local, non-sandboxed evaluator. Solver-facing material is confined to candidate/; do not expose this directory in a blind attempt.
