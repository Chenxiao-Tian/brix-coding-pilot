# Verification record

The public inputs, scoring code, reference program, stored answer and runner were fingerprinted in [freeze.json](freeze.json) before the v3 trials. The subsequent QA utilities are separately covered by the package manifest. The public files and reference source did not change during evaluation.

## Independent computation

The public array checker accumulates the 325 unordered pair contributions. The independent implementation aggregates taps and uses the frequency domain. For the plate, the public checker uses folded histograms and exact cyclic dot products. The independent computation expands the opposite paths, uses linear convolution with wraparound and compares it to an FFT reconstruction. It solves a separate linear program for the certificate lower bound. See [independent_result.json](qa/independent_result.json).

Both implementations matched all 24,700 frames. The independent evaluator also refined 231 interior peaks over the 81 state/outage cases, plus endpoints. Its largest numerical value was 0.3053265231, at state 2, missing element 25 and fractional detuning about 0.018827. This local refinement is diagnostic. Acceptance relies on the upper and lower bounds in the specification.

| Taper applied to the gated plant | Numerically refined worst amplitude |
|---|---:|
| All multipliers equal to 1 | 0.5347553867 |
| Optimized assuming all gate gains equal 1 | 0.3101181401 |
| Optimized using calibrated gate gains | 0.3053265231 |

All three use the original budget. Compared with equal multipliers, the fitted design reduces peak magnitude by about 42.90% (4.87 dB). Compared with the independently optimized gate-blind taper it reduces peak magnitude by about 1.55%. These are synthetic-field amplitudes. No measured power-savings claim follows.

## Scoring regression

[All 111 cases](qa/mutation_checks.jsonl) agreed with their expected outcomes and with the independent checker. There were 14 acceptances and 97 rejections. The largest recorded certificate difference was below 6.2e-15. The set includes alternate valid orientations and ordering, global scaling with compensated steps, single-frame and single-row alterations, incorrect bank assignments, budget and dual violations, and malformed JSON. A one-step error leaves 17,999 plate frames correct and still fails because 30 lag entries change.

## Generalization within the construction family

[Five new seeds](qa/additional.jsonl) changed the underlying geometry, probes and gates with the same design parameters. In each test, only the public files were passed to the solver. All five reconstructed the array and the plate up to the documented sign, permutation and common-scale choices. The gate design passed in every case.

[Structural tests](qa/variants.jsonl) also vary the manufacturing parameters. Their parameters are available to the test generator. The solver reads the resulting measurements, gate commands and spare-module samples.

| Test | Modes | Coupling scales | Line pairs | Three response orders |
|---|---:|---|---:|---|
| Frozen | 151 | 9, 23 | 37 | 3, 5, 7 |
| 31001 | 139 | 3, 15 | 30 | 5, 7, 9 |
| 31002 | 144 | 6, 8 | 33 | 9, 5, 3 |
| 31003 | 158 | 8, 29 | 32 | 7, 11, 5 |

The [initial variant log](qa/variants_initial.jsonl) records a generator exception before any input was produced for the third variant. Its first latent Gram matrix was singular modulo 61. The generator now tests invertibility and draws a new basis from the same deterministic stream before forming commands or responses. It writes a [diagnostic](qa/variants_stderr.txt) for any rejected draw. This change affects only the auxiliary generator. Rebuilding the scored instance reproduced all four frozen inputs and the accepted calibration up to symmetry. No blind run was discarded because of these tests.

In the [next development run](qa/variants_overflow.jsonl), the order-11 auxiliary generator used signed 64-bit exponentiation before modular reduction. Residues 53 through 60 overflow at that order, producing a response outside the stated test family. The reference estimator rejected that variant. The generator now uses Python's exact modular powers for the entire small lookup table. The frozen orders 3, 5 and 7 were unaffected. The full three-variant run then passed with the unchanged reference solver, including order 11. The original four inputs were rebuilt and checked again. Both earlier diagnostic records are retained, and neither entered blind scoring.

These tests establish empirical behavior within the chosen family. They do not establish recovery for every random design. In particular, an instance may have insufficient isolated probes, rank deficiency or cancellations during the direction screen. The official input for this task is the one frozen archive.
