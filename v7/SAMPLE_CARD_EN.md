# Brix coding pilot — v7 screening record

Three original tasks were frozen before separate fresh solver attempts: DeltaLedger (transactional incremental graph relations), SpanWeave (compressed persistent document histories), and AsterScope (exact temporal queries over circuit-defined state spaces). All three final submissions passed their respective independent automatic evaluators. These are three distinct tasks with one attempt each, not a three-sample batch for one task.

DeltaLedger passed 49 behavioral methods, nine resource families, and nine independent full-state checks. SpanWeave passed six public methods, 10,127 independent query assertions over 240 branching commits, and three full resource families. AsterScope passed all six validation, semantic, random-graph and large encoded-state groups. Reference controls passed. Manual source inspection found no fixture-specific answers or evaluator interference; it is not a correctness proof or a filesystem-access attestation.

Each exploratory invocation requested `gpt-6.2-astra` with `max` reasoning and a fresh context. No short coding deadline or private-grader feedback was imposed. Actual served model identity, token accounting, externally enforced isolation, and equivalence to Brix's eight-hour configuration are unverified. Formal Brix pass@3 is therefore not reported, and none of these tasks is claimed difficulty-qualified.

The public release contains only candidate inputs and aggregate status. A separate review package retains references, evaluators, raw evidence, and every final model submission. Candidate ZIP/tar.gz archives have been extracted and verified against pre-run hashes. Historical v4 answers remain elsewhere in this repository; use a candidate-only environment for any independent solve.
