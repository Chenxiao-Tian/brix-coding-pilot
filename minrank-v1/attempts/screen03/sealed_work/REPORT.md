# Attempt screen03 — final report

## Outcome

**NO SOLUTION FOUND.** The explicit coefficient vector in /work/answer.json produces a matrix of exact GF(2) rank **121**. The target is rank at most 64. The supplied checker reports passed = **False** and exits **1**. This is the best explicit candidate found in this attempt; no optimality claim is made.

Candidate source: the kernel-constrained Gray-code search, retained in best_kernel.json.

```json
{"mask_hex": "0x69fadc6a10262a4337652f0cc8b8af94a1ef0b040141f4b09bcf7cca13cb493edf988268221ef671ace92905d0025e2c1ffdbe6"}
```

The file candidate_certificate.json contains the resulting 128 matrix rows and an independently verified basis of its 7-dimensional right kernel. The affine coefficient of M0 is fixed to one throughout.

## Computations performed

1. **Input and structural screens.** Exact ranks of all 513 input matrices: rank 128 for 169, rank 127 for 293, rank 126 for 49, and rank 125 for 2. The flattened matrices have dimension 513. MT19937 word-recurrence screens in both limb orders, byte orders, and forward/reverse row orders found zero matching recurrences in 1,936 tests per variant. Berlekamp–Massey screens on 50,000 and 170,000 training bits, in either row-bit order, gave linear complexities near half the training lengths and prediction errors near one half; no usable recurrence was obtained.

2. **Exhaustive low-weight search.** Evaluated all coefficient vectors of weights 0, 1, 2, and 3, and their complements: **44,740,098 candidates**. Minimum observed rank was **123**. Runtime recorded by the C++ search was **405.06 seconds**. The rank routine uses four-column lookup tables and exact 128-bit XOR elimination.

3. **Kernel-constrained affine search.** Imposed zero columns 0, 1, and 2. The 384 affine equations have rank **384**, leaving **128** free coefficient bits. Constructed a particular solution and a complete basis of this affine solution space, then enumerated a Gray-code subspace. The long run recorded **170786816 candidates**, minimum rank **121**, and **1800.28 seconds**. The preliminary one-million-candidate benchmark is an overlapping prefix of this run, not an additional million distinct candidates.

4. **Executed SAT searches.** Built CryptoMiniSat models with exact affine-space XOR equations, Boolean AND constraints for matrix factor products, and parity equations. Initial rank-124 runs compared native parity against CNF parity for the factor equations. A rank-120 run and the target rank-64 run followed. The rank-64 model fixes the first 56 factor rows to coordinate rows and uses ordered pivot choices for the remaining eight factor columns. Every satisfying assignment would give a concrete rank-at-most-64 matrix, but this gauge restricts the search; a negative or timed-out run is not a proof that the unrestricted problem is unsatisfiable.

Completed SAT calls:

| Target rank | Gauge rows | Variables | Factor parity | Solve seconds | Result |
|---:|---:|---:|---|---:|---|
| 124 | 124 | 80880 | native XOR | 64.58 | unknown / time limit |
| 124 | 124 | 143856 | CNF | 23.71 | unknown / time limit |
| 120 | 120 | 262592 | CNF | 62.18 | unknown / time limit |

Timing note: the canonical-pivot routine reused its build-timer variable as a loop index, so the raw build_seconds fields in its logs are invalid and are not used in this report. The independent supervisor and process wall-time measurements are unaffected. The model variable and product counts are also unaffected.

Target model build record:

```text
rank_target=64; fixed_initial_rows=56; variables=1186284; AND_products=586240; requested_solver_cpu_limit=1700 seconds
```

Supervisor records:

```json
[
  {
    "name": "kernel_long",
    "start": 0.0013303756713867188,
    "pid": 8
  },
  {
    "name": "sat120cnf",
    "start": 0.001959562301635742,
    "pid": 9
  },
  {
    "name": "sat120cnf",
    "exit": 0,
    "elapsed": 66.03895974159241
  },
  {
    "name": "sat64canonical",
    "start": 66.05357599258423,
    "pid": 10
  },
  {
    "name": "sat64canonical",
    "wall_timeout": 1730
  },
  {
    "finished_wall_seconds": 1800.6636500358582,
    "gray_exit": 0,
    "sat_exit": -15
  }
]
```

## Exact verification

The final candidate was reconstructed with the public matrix_for_mask function and ranked with the public gf2_rank. The following public command was executed:

```text
python3 /task/check_answer.py /work/answer.json --instance /task/instance.json
```

The C++ rank engine was compared against the public Python routine on 742 matrices: all 513 public matrices, 129 constructed matrices of exact ranks 0 through 128, and 100 random affine candidates. Validation passed: **True**. Details are in engine_validation.json.

## Programs and commands

All local work used the controller entry point for attempt screen03. Principal inner commands:

```text
g++ -O3 -march=native -std=c++20 /work/search_lowweight.cpp -o /work/search_lowweight
/work/search_lowweight 3
g++ -O3 -march=native -std=c++20 /work/search_kernel.cpp -o /work/search_kernel
/work/search_kernel 268435456 1800
python3 -u /work/run_long.py
```

The target SAT invocation was attempt(64, 56, 1700, True, True) from search_sat.py, with an additional 1,730-second wall limit in the supervisor. Timeouts are recorded as timeouts, not as mathematical success or unsatisfiability.

Retained files include the answer, exact-check output, candidate certificate, C++ sources, SAT model source, kernel affine basis and coefficient mappings, search logs, and supervisor time records.

General algorithm research used public CryptoMiniSat documentation and the primary paper *Improvement of algebraic attacks for solving superdetermined MinRank instances* (Bardet and Bertin, https://arxiv.org/abs/2208.01442). No private instance answer or construction witness was accessed.

Report generated at 2026-12-07T16:21:01.833045+00:00.


## Additional unrestricted rank-64 factorization search

After the longer searches, executed attempt(64, 0, 240, True, True), with a separate 270-second wall limit. This version fixes no initial factor rows. It writes A = UV with U of size 128 by 64 and V of size 64 by 128, and chooses ordered pivot rows to put U into canonical column-echelon form. It covers every rank-at-most-64 matrix: extend its column space to dimension 64 if necessary, choose a canonical basis U, and express its columns in that basis to obtain V.

Model build record:

```text
rank_target=64; fixed_initial_rows=0; variables=1600096; AND_products=790528; requested_solver_cpu_limit=240 seconds
```

Measured process outcome:

```json
{
  "returncode": null,
  "wall_timeout": true,
  "wall_limit_seconds": 270,
  "elapsed_seconds": 270.08040618896484,
  "target_rank": 64,
  "gauge_rows": 0,
  "canonical_pivots": true,
  "solver_cpu_limit_seconds": 240
}
```

Completed solver record, if one was returned before the wall limit:

```json
[]
```

The final explicit candidate still has exact rank 121; the public checker reports passed = False. A time-limited unknown result does not establish unsatisfiability.

Final report updated at 2026-12-07T16:25:56.926576+00:00.
