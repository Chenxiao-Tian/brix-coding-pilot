# Brix coding pilot: PatchFlux-T v10

**Task ID:** patchflux-t-v10  
**Domain:** transient nonlinear mixed finite-element inverse problems.  
**Candidate exports:** Brix_PatchFlux_T_v10_Candidate.zip and .tar.gz.

Implement patchfluxt.solve(problem) using Python 3.12, NumPy 2.3.5 and SciPy 1.17.0. The task couples nonlinear state evolution, storage, conservative transfer between changing finite-element spaces, material and geometry parameters, physical observations, and derivatives of the complete time-history objective. Return the discrete states, transferred pressures, observations, objective, full gradient and requested joint Hessian–vector products. The public contract defines the algebra, input/output types and ordering, consistency conditions and numerical tolerances; it does not prescribe an implementation algorithm.

The ten-file candidate export contains the incomplete scaffold, public tests, dependency pins and three exact full JSON workloads. Each full input has a 600-process-CPU-second limit, 4,096 MiB peak RSS and an 8,192 MiB address-space ceiling. The 1,800-second wall watchdog is infrastructure protection. These are submitted-code execution limits.

**Freeze:** 2026-12-03 09:57:40 UTC.  
**Frozen manifest SHA-256:** da10ac62c783671b799809577af2dce09646c222011c13cf55822d8f8a6b3674

**Engineering evidence:** a complete reference preflight passed 24 gates: 21 semantic groups covering 25 valid and 28 invalid calls, and three full workloads. Independent review verified 96 recorded artifact hashes. Three public tests passed; twelve saved incorrect-algorithm outputs were replayed and rejected. The full reference processes used 11.538069, 6.829982 and 38.172110 CPU seconds, with peak RSS of 472,992, 329,068 and 1,258,364 KiB.

**Execution provenance:** the complete numerical preflight used an earlier worker and grading wrapper. Before freezing, five contract/protocol findings were resolved. The final wrapper passed focused controls and transport of an already-recorded result; independent review verified 40 focused artifact hashes. Reference mathematics, oracle answers, numerical checks and workload bytes remained unchanged. The full numerical preflight was not repeated under the final wrapper. The final independent audit mapped 18 acceptance/resource/integrity branches and found no remaining reviewed blocker. These are engineering results, not model attempts.

**Observed model result:** one fresh screen launched at 2026-12-03 09:58:07 UTC, requesting gpt-6.2-astra/max with a new context. The final submission passed 24 numerical/resource gates, the separate scope check and three independently replayed public tests. Its three full processes used 1.440836, 0.877013 and 3.350044 CPU seconds, with peak RSS 116,544, 91,148 and 265,532 KiB. Independent source review found no prohibited implementation pattern; 21 source files and 192 grade artifacts were hash-verified. The final model grade also freshly ran all 24 reference controls under the frozen final wrapper, separately from the historical prefreeze evidence above. This success is retained. It does not demonstrate the requested difficulty or establish formal Brix qualification.

For a future confirmation stage when warranted, the selected local policy is three independent fresh attempts on one unchanged freeze, with the same requested model/tools and an eight-hour (28,800-second) coding wall-clock ceiling per attempt. Existing screen protocols are unchanged. This wall-clock convention is not asserted to equal Brix's ambiguous token-budget label.

Actual provider deployment, token usage, formal Brix runner/budget equivalence and enforced isolation remain unverified; formal pass@3 remains null. Give a solver only the candidate export. References, private evaluators, raw submissions and detailed evidence are provided separately to reviewers.

This is an original benchmark candidate, not official FrontierCode content or a Brix/Google acceptance decision.
