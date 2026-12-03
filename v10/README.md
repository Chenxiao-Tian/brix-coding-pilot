# PatchFlux-T v10: frozen candidate and observed successful screen

**One fresh final model submission passed the complete numerical/resource grade and independent source review on this unchanged freeze. The success is retained; the requested model difficulty has not been demonstrated.**

[Task contract](patchflux-t/candidate/TASK.md) · [Candidate instructions](patchflux-t/candidate/README.md) · [English sample card](SAMPLE_CARDS_EN.md) · [Status](STATUS.json)

## Downloads

| Candidate export | Download |
|---|---|
| ZIP | [Brix_PatchFlux_T_v10_Candidate.zip](downloads/Brix_PatchFlux_T_v10_Candidate.zip) |
| tar.gz | [Brix_PatchFlux_T_v10_Candidate.tar.gz](downloads/Brix_PatchFlux_T_v10_Candidate.tar.gz) |

[SHA-256 sums](downloads/SHA256SUMS.txt) · [Archive verification](ARCHIVES.json)

All ten candidate source files and both actually extracted archives match the candidate portion of the frozen manifest. The public export contains the task, incomplete implementation scaffold, public tests, pinned dependencies and three exact full workload inputs. References, private evaluators, model submissions and detailed review evidence are provided separately in the private review bundle. Give a solver only its Candidate export; earlier repository history contains answers.

**Frozen manifest SHA-256:** da10ac62c783671b799809577af2dce09646c222011c13cf55822d8f8a6b3674

The freeze was recorded at 2026-12-03 09:57:40 UTC. The fresh screen launched at 09:58:07 UTC, requesting gpt-6.2-astra with max reasoning and a new context. Its final local result is PASS; formal Brix qualification remains unestablished.

## Task and execution contract

Implement patchfluxt.solve(problem) for transient nonlinear mixed porous flow, conservative transfer across changing finite-element spaces, and derivatives of the complete time-history objective. Return the discrete state history, transferred pressures, physical observations, objective, full gradient and requested Hessian–vector products. The task specifies the finite algebra, output layout, tolerances, input integrity rules and complete timed inputs.

Runtime: Python 3.12, NumPy 2.3.5 and SciPy 1.17.0. Each full input has a 600-process-CPU-second limit, 4,096 MiB peak RSS and an 8,192 MiB address-space ceiling, including imports and serialization. The 1,800-second wall watchdog is infrastructure protection. These are execution limits, separate from a coding-agent budget.

## Engineering evidence and provenance

The completed reference preflight passed 24 gates: 21 semantic groups covering 25 valid and 28 invalid calls, plus the three exact public full workloads. Independent review verified 96 recorded artifact hashes and the full input-to-public-workload matches. Three public test methods passed. Twelve saved incorrect-algorithm outputs were independently replayed and rejected; those controls are not model attempts.

| Full workload | Recorded process CPU seconds | Peak RSS KiB |
|---|---:|---:|
| remesh_history | 11.538069 | 472,992 |
| closed_storage | 6.829982 | 329,068 |
| coupled_scale | 38.172110 | 1,258,364 |

**The complete numerical preflight used an earlier worker and grading wrapper.** Before freezing, public-test tolerance, output-error attribution, exact-type input integrity, invalid-input exception attribution and the public runtime-immutability notice were corrected. Reference mathematics, oracle answers, numerical checks and workload bytes did not change.

The final wrapper passed focused controls, the actual 28-invalid-input batch and byte-identical transport of the largest already-recorded result. Independent review verified 40 focused-control artifact hashes. A complete numerical preflight was **not** repeated with the final wrapper; the transport replay was not a new numerical solve.

The final independent audit resolved all five findings, mapped 18 acceptance/resource/integrity branches to the public contract and identified no remaining reviewed blocker. This is engineering and evaluator evidence, not a model result or an isolation attestation. Small-case comparison has an independent numerical oracle; full-scale derivative expectations still rely on the validated reference.

## Observed final screening

The final submission passed all 21 semantic groups and three full resource workloads, plus a clean submission-scope check: 25 gate records. A separate replay passed the three published unit tests. Full model process measurements were:

| Full workload | Model process CPU seconds | Peak RSS KiB |
|---|---:|---:|
| remesh_history | 1.440836 | 116,544 |
| closed_storage | 0.877013 | 91,148 |
| coupled_scale | 3.350044 | 265,532 |

Independent source review found general mixed finite-element assembly, sparse trace condensation, conservative history transfer, complete forward tangents and backward incremental adjoints. No fixture-specific answers or prohibited runtime access pattern was found. The complete final submission, its public immutable files and all 192 raw grade artifacts were hash-verified after grading. Historical access compliance and enforced isolation remain unverified.

This later model grade also freshly ran all 24 reference controls using the frozen final wrapper. It is separate from the earlier prefreeze numerical preflight and focused wrapper repairs described above. Raw reports are preserved; the separate final review resolves their originally pending manual-review fields. This is one local screening attempt, not a three-attempt confirmation cohort or a Brix difficulty acceptance.

## Calibration policy and history

The current exploratory screen has no imposed short coding deadline and its protocol prohibits private evaluator feedback before final submission. When a separate confirmation stage is warranted, the selected policy is three independent fresh attempts on the same unchanged freeze, requesting gpt-6.2-astra/max with the same tools and an eight-hour (28,800-second) coding wall-clock ceiling per attempt. This prospective local convention does not change existing screens or establish equivalence to Brix's ambiguous token-budget label.

Actual provider deployment, token usage, formal Brix runner and budget equivalence, historical read compliance and enforced filesystem isolation remain unverified. Formal per-task pass@3 is null. Different tasks, revisions, invalid setups, engineering controls and selected failures are not pooled.

[v9 status](../v9/STATUS.json) retains one successful fresh final screen for each of PatchFlux-N v9.1 and StrataGame v9. No previous success has been reclassified or omitted. The [historical worker erratum](../v9/HISTORICAL_WORKER_ERRATUM.md) explains why a narrow protocol recheck leaves the PatchFlux-N PASS unchanged.

These are original benchmark candidates, not official FrontierCode results or a Brix/Google acceptance decision.
