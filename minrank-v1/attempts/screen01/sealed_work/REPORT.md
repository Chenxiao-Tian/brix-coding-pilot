# Attempt screen01 — factual report

## Outcome

**Not solved.** The best saved coefficient vector has exact GF(2) rank **121**, above the required bound 64. The exact public checker returns **false**, with exit code 1. No rank-at-most-64 matrix was found.

The submitted `answer.json` contains this explicit mask:

```json
{"mask_hex": "0x748991ffb9d05215d94d96b73a3188b03d9ef19d50f4295ea8566e18740d26c68efc6f5b304503e7621a7e698032232f005d20396570e7d0dd5d44c6ee9e7360"}
```

Its source is `fastkernel_best.json`. `checker_output.json` contains the final public-checker output, and `candidate_evaluations.json` contains the retained candidate evaluations.

## Executed computations

| Method | Measured result |
|---|---|
| Baseline binary linear algebra | Direction-space dimension 512; dimension including M0 is 513. Individual ranks: 125 twice, 126 49 times, 127 293 times, 128 169 times. M0 has rank 127. |
| Exhaustive sparse masks | Tested all 44,740,098 masks of weight at most 3 or at least 509; no pass. Native runtime 193.420 s. Exact elimination rejected a mask once it exhibited 65 independent rows. |
| Four zero coordinate columns | 8557 systems attempted; 5,145 consistent candidates; rank histogram: 4,832 of rank 124, 309 of rank 123, 4 of rank 122. Runtime 150.007 s. |
| Reduced-space kernel search | Forced columns 0, 1, and 2 to zero, giving a 128-dimensional affine coefficient space. Tried 785,831 further kernel constraints, with 479,570 consistent systems and 784,850 explicit candidates. Found rank 121 after 93.431 s. |
| Patterned masks | Tested 493,777 masks: periods 1–16, intervals and complements, small Python seeds, and selected strings/hashes. No pass. |
| Native-XOR factorization, original row order | unknown; 924.856 s elapsed. Requested solver limit 900 s; 998,408 conflicts; measured solve wall time 922.217 s. |
| Native-XOR factorization, expanded Gaussian limits | Controller wall-time limit reached after 1,050 s; exit -9; no verdict. Row permutation seed 712365; requested solver limit 950 s, controller limit 1,050 s. |
| CNF parity-gate factorization | No final mathematical verdict returned; full execution and any interruption are retained in the log and controller receipt. Row permutation seed 90231; requested solve limit at most 400 s, reserving time before the deadline. |
| Linear structure tests | All 12 tested systems were inconsistent: symmetric, persymmetric, Toeplitz, Hankel, diagonal, zero row/column blocks, block diagonal, paired rows/columns. Both left and right idealizers have dimension 1. |
| Direct recurrence tests | No MT19937 prediction match under the tested word/byte/row transformations. Berlekamp–Massey complexities on 50,000/180,000 bits were 25,000/90,002 in one bit order and 25,001/90,001 in the other. |
| Generator-seed/stream tests | No matches in four NumPy variants over 65,559 seeds each; Python `randrange(2)` prefixes over 65,922 seed states; 58,988 SHAKE streams and 104 SHA-256 counter streams. The C++ Python generator was checked against Python for seeds 0, 42, and 65,535. |

## Exact models and their limits

The factorization models require every lower row to be a GF(2) linear combination of the upper 64 rows. This is an exact sufficient condition for rank at most 64. A fixed row-basis chart need not contain every rank-64 witness; different deterministic row permutations were used in later runs. Unknown results do not prove unsatisfiability.

The native-XOR encoding has 537,088 variables, 16,384 XOR equations, and 1,572,864 AND-definition clauses. The second run set `maxmatrixrows=20000`, `maxmatrixcols=600000`, and `autodisablegauss=0`. The third encoding represents all matrix entries by affine XOR equations and expresses multiplication parity using CNF gates: 1,053,184 variables and 3,637,248 gate clauses. It uses Gaussian limits of 20,000 rows and columns and disables automatic XOR discovery.

Toy-instance validation is recorded in: `factor_sat.log`, `factor_sat_gauss.log`, `factor_sat_cnf.log`. Each successful toy check recovered a matrix of rank at most 6 in a planted 12-by-12 instance.

The initial CNF-model invocation rejected an unsupported gates option before solving; that option was removed for the subsequent run. The expanded-Gaussian command was killed at its 1,050-second wall-time limit (controller reported timed_out=true, exit -9). Neither event is a mathematical verdict. The zero-column constructions and seed hypotheses cover only restricted candidate sets. Their failures do not exclude the guaranteed solution. All ranks reported for retained candidates were checked exactly over GF(2); no real-valued rank estimate was used.

## Commands and retained artifacts

All local commands ran through the supplied `controller.py exec screen01` entry point. Main executed programs are retained in `/work`: `sparse.cpp`, `constrain.py`, `reduce_three.py`, `fastkernel.cpp`, `patterns.cpp`, `factor_sat.py`, `factor_sat_gauss.py`, `factor_sat_cnf.py`, `structures.py`, `idealizer.py`, `prng_check.py`, `numpy_seed_scan.py`, `python_seed_scan.cpp`, and `hash_stream_scan.py`. Their logs and measured-result JSON files are retained alongside them.

Final exact check:

```sh
python3 /task/check_answer.py /work/answer.json --instance /task/instance.json
```

The public CryptoMiniSat [README](https://github.com/msoos/cryptominisat/blob/master/README.md) and [option definitions](https://github.com/msoos/cryptominisat/blob/master/src/main.cpp) were consulted solely for solver configuration. Instance outcomes above are from executed computations.

## Final additional transform check

The additional 32-bit word bit-reversal scan returned: `{"additional_transformations_tested": 96, "candidates_tested": 0, "elapsed": 0.19830536842346191, "match": null}`. This supplements the earlier MT tests.

The final corrected CNF run did not write a result JSON. Its retained log records how far it ran; no SAT/UNSAT claim is made for that execution.

The corrected final CNF invocation reached its 470-second controller wall-time limit and was killed with exit code -9 (command 1796660379408771243-2b521854). It returned no mathematical verdict. The last retained progress line reported approximately 20,000 conflicts. The public checker still reports exact rank 121.
