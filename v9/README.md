# v9: frozen candidates and observed screening

**PatchFlux-N v9.1 and StrataGame v9 each have one successful fresh final screen, with complete private grading and source review. Every success is retained. Neither task has demonstrated the requested difficulty.**

[Machine-readable status](STATUS.json) · [English sample cards](SAMPLE_CARDS_EN.md) · [Archive verification](ARCHIVES.json) · [SHA-256 sums](downloads/SHA256SUMS.txt)

## Candidate downloads

| Task | Contract and instructions | ZIP | tar.gz |
|---|---|---|---|
| PatchFlux-N v9.1 | [Task](patchflux-v9.1/candidate/TASK.md) · [README](patchflux-v9.1/candidate/README.md) | [ZIP](downloads/Brix_PatchFlux_N_v9_1_Candidate.zip) | [tar.gz](downloads/Brix_PatchFlux_N_v9_1_Candidate.tar.gz) |
| StrataGame v9 | [Task](stratagame/candidate/TASK.md) · [README](stratagame/candidate/README.md) | [ZIP](downloads/Brix_StrataGame_v9_Candidate.zip) | [tar.gz](downloads/Brix_StrataGame_v9_Candidate.tar.gz) |

Both source trees and all four extracted archives match the candidate portions of their frozen manifests byte for byte. Only candidate inputs and summary records are public in this update. References, private evaluators, submitted solutions and detailed review evidence are provided separately in the private review bundle. Give a solver only its Candidate export; earlier repository history contains answers.

## PatchFlux-N v9.1

Implement a nonlinear mixed finite-element inverse problem with material and geometry parameters, nonconforming interfaces, physical constraints, observations, a full gradient and joint Hessian–vector products. The frozen contract states the numerical tolerances and resource limits.

The fresh final submission passed 28 numerical/resource gates and a clean scope check, for 29 gate records. Its three full processes used 0.719084, 0.758028 and 1.497619 CPU seconds, with peak RSS of 78768, 95040 and 137884 KiB. Independent source review found no prohibited implementation pattern. Historical file-access compliance and enforced isolation remain unverified. This successful outcome is retained; it does not demonstrate the requested difficulty.

Freeze SHA-256: **50c5fbe7b7c7f13c9ba9be140feaa61accc9e1615d7036d7916ba8a97ab51e9c**

The original v9 screen was interrupted before private grading because of an acceptance-contract mismatch. It remains one invalid setup and zero model failures. The v9.1 correction makes an extra HVP symmetry check diagnostic and explicitly states the pressure-integral, gauge and balance tolerances; it is not evidence of increased difficulty. The historical v8/v8.1 errata and original outcomes remain preserved.

## StrataGame v9

Implement exact two-player max-parity game synthesis from Boolean circuits, returning both winning regions, positional policies and exact aggregate values in a decision-DAG certificate. Every correct policy and conforming serialization is accepted.

The freeze was recorded at 2026-12-03 09:24:56 UTC; a fresh screen launched at 09:25:17 UTC and its final submission was captured at 09:54:52 UTC. The model submission passed all 35 batches/cases, covering 1,630 valid small inputs, 42 invalid inputs and eight full inputs, plus ten public test methods. Its 20-bit and 24-bit coupled cases used 6.230938 and 62.915706 process CPU seconds, with peak RSS 141,408 and 1,160,932 KiB. The separate 24-bit certificate checker used 215.427457 CPU seconds. Independent static review found general exact algorithms with structurally verified optimizations and no prohibited implementation pattern. All 20 captured files, the frozen task and 141 graded result artifacts were hash-verified after grading. This is one successful local screening attempt, not three attempts or a Brix difficulty qualification. Historical file-access compliance and enforced isolation remain unverified.

The original 64/80/96-bit encoded arenas admit small strategic quotients. Their nominal state-space sizes do not establish strategic difficulty. The 24-bit feedback case has 16,777,216 states and recorded same-controller winner-flip witnesses. This is meaningful feedback evidence, not a lower bound on model difficulty.

The public limit is 1,200 process CPU seconds and 6,144 MiB peak RSS for coupled-register full cases, and 120 CPU seconds and 3,072 MiB for the other stated profiles. The complete 24-bit reference process used 244.658272 CPU seconds and 2,592,784 KiB peak RSS; its separate checker used 223.250781 CPU seconds.

Freeze SHA-256: **3ba945262203fe84bff67a766411b8888605337da997414868af90cf0d6afaed**

## Calibration boundary

The existing local screens requested the gpt-6.2-astra option with max reasoning and a new context. Their protocols provide no private evaluator feedback before the final submission and impose no artificially short coding deadline.

For a future confirmation stage when warranted, the selected local policy is three independent fresh attempts on the same unchanged freeze, requesting gpt-6.2-astra/max with the same tools and an eight-hour (28,800-second) coding wall-clock ceiling per attempt. This prospective convention does not change existing screens and is not asserted to equal Brix's ambiguous token-budget label.

The actual provider deployment, token usage, formal Brix runner, token-budget equivalence and enforced filesystem isolation remain unverified. Formal per-task pass@3 remains null; different tasks, revisions and invalid setups are not pooled.

[PatchFlux-T v10](../v10/README.md) also has one successful fresh final screen with complete grading and source review; no difficulty qualification is claimed. These are original benchmark candidates, not official FrontierCode results or a Brix/Google acceptance decision.

## Historical worker erratum

The [protocol erratum](HISTORICAL_WORKER_ERRATUM.md) records a direct recheck of all 50 existing semantic calls, including 23 malformed calls. The PatchFlux-N v9.1 PASS and immutable historical records remain unchanged; this was not a new model attempt or full numerical/resource grade.
