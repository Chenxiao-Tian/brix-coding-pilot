# DeltaLedger v6 — engineering sample card

**Task ID:** `deltaledger-v6` · **Version:** `6.0.0` · **Task count:** 1  
**Language:** Python, standard library only · **Evaluation platform:** Linux x86-64 / CPython 3.12  
**Origin:** original synthetic, AI-assisted engineering task; not an official FrontierCode task or a real upstream issue.

## Objective

Upgrade a working full-recomputation engine into an incremental materialized-view service. It must preserve bag semantics across a shared relational DAG, support recursive directed-graph reachability, commit simultaneous source changes atomically, return exact historical retry receipts, and recover correctly across journal/checkpoint fault boundaries.

Reachability supports cyclic data graphs, alternate paths, edge multiplicities, deletions, nested recursive views and downstream relational consumers. Query-plan acyclicity does not imply data-graph acyclicity. A failure downstream of a recursive view must leave the entire transaction unchanged.

## Candidate input

The separate Candidate ZIP or tar.gz contains the complete behavioral contract, documented storage compatibility surface, legacy source, six public example tests and seven executable resource workloads. Editable paths are `ivm/**` and added `submission_tests/**`. Reference algorithms, hidden tests, grader code and prior solver submissions are excluded.

Alternative implementations are accepted on observable correctness and resources. The task does not demand a prescribed algorithm, a minimum line count, a long running time or failed intermediate attempts.

## Acceptance evidence

The frozen reference passes **45 automatic test methods and seven resource workloads**. An independent full-recomputation/BFS oracle supports 625 fixed-seed transaction checks within those methods. **Fourteen executable incorrect-behavior controls** are rejected. Update-phase CPU is limited to 10 seconds per workload; lifetime peak RSS to 1.5 GiB. The durable workload also bounds storage growth. Parent-side OS measurements and reference preflight are recorded.

Automatic PASS is subject to manual implementation and provenance review. The supplied evaluator is for trusted local engineering use and is not an adversarial execution sandbox.

## Calibration status

The previous v5 task had **three automatic exploratory successes** and is retained as superseded history, not marketed as meeting the requested difficulty. v6 used separately frozen inputs and a new three-attempt batch. **All three v6 final submissions also automatically passed all 45 test methods and seven resource workloads.** This is therefore an engineering sample, not a difficulty-qualified submission. All outcomes are preserved in the private review package's `evidence/exploratory/SUMMARY.json`.

Brix requested “GPT 6.2 max”, “pass@3 < 1”, “8 小时 token 预算” and three rounds. Exact deployment, harness, budget accounting and enforced isolation are not yet verified. Local probes request the available `gpt-6.2-astra` / `max` option in new contexts but do not establish equivalence to that target or its budget. No formal target difficulty or customer acceptance is claimed.

For exactly three accepted-or-rejected independent attempts on one task, the standard pass@3 estimator is 0 if all three fail and 1 if any succeeds. Partial or invalid runs remain separate rather than being converted into model failures.

## Reviewer entry points

`REVIEW_CN.md` gives the Chinese handoff. `review.py` reproduces engineering checks. `MODEL_RUN_PROTOCOL.md` and `calibration/` support a frozen formal run once the actual Brix configuration is available. The private reviewer archive includes the reference, independent tests, fault controls, raw evidence and preserved v5 history. It must not be provided to a solver.
