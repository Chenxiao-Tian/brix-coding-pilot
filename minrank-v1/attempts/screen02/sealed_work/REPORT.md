# Independent solve report: screen02

## Outcome

No vector of rank at most 64 was found. The best explicitly retained coefficient vector has **exact GF(2) rank 121**. The supplied checker returns **false**, with process exit code **1**. This is not a solution to the requested rank bound; no claim of optimality or impossibility is made.

The final submission is `/work/answer.json`. Its coefficient of M0 is fixed to one through the public matrix construction. The 512 selectable coefficients are encoded by the following hexadecimal mask, where bit i selects M(i+1):

```text
29d64ba8541a0258ac9e289bb363d5039b8f9b88047205205c1aace6b5ce229da56ac9cb2ef8e6083873f674eb925f28e0e873f52560cd80c9412148753383dc
```

The exact checker output is retained in `/work/check_result.json`; the automatically gathered run measurements and evaluated candidate files are in `/work/summary.json`.

## Public-data checks

- Loaded only the public `/task/instance.json`, task instructions, environment manifest, protocol declaration, and public checker.
- Exact flattened dimension of M0 through M512: 513. Thus the affine space does not contain the zero matrix by a linear dependence of these supplied matrices.
- Individual ranks of the 513 matrices: 169 of rank 128, 293 of rank 127, 49 of rank 126, and 2 of rank 125. M0 has rank 127.
- Initial zero, all-ones, and single-selected-matrix coefficient tests: best rank 126.
- 9,338 prefix, suffix, periodic, and alternating-block coefficient patterns: best rank 125.
- The tested matrix-ratio power space has dimension 128; its common centralizer with a second ratio has dimension 1. The common self-adjoint-form space for the two ratios has dimension 0.
- The selectable 512-dimensional matrix code, normalized to contain the identity, has left and right idealizer dimensions 1. A single additional generator already gives these upper bounds; the identity supplies the matching lower bound.

These are specific structural checks, not a proof of randomness or a proof that every useful structure is absent.

## Explicit candidate searches

### Kernel-conditioned search

Solved the 384 affine linear constraints that force the first three columns to zero. This leaves 128 free coefficient variables. For each fourth kernel-vector guess, solved the resulting 128 by 128 linear system and, when consistent, formed and ranked the complete matrix over GF(2).

- 3,000,000 kernel-vector guesses.
- 1,830,335 consistent guesses, each producing an explicit coefficient vector (not asserted distinct).
- 124.623 seconds measured by the C++ search.
- Best rank 121, first obtained at guess 54,208.
- The public verifier independently confirms rank 121 for `/work/kernel_best.json`.

This search uses a restricted affine slice with three fixed kernel vectors; it does not cover all possible solutions.

### Sparse and nearly full coefficient vectors

Enumerated coefficient masks of weight zero through three and their complements. The completed enumeration position was 44740098; the full two-family total is 44,740,098. The first run checked 42,000,000 candidates in 903.136 seconds and reached rank 123. A continuation skipped the already checked prefix and processed the remainder. Its log is `/work/sparse_remaining.log`.

### Small-seed coefficient pools

Generated 524360 explicit coefficient vectors from 65545 seeds. Methods were Python `getrandbits(512)`, 512 calls of `getrandbits(1)`, 512 calls of `randrange(2)`, and eight NumPy PCG64 raw outputs, each in ordinary and reversed bit order. All vectors were explicitly evaluated with exact binary rank. Best rank was 124. Generator first-row tests against the public basis produced no matches.

## Direct rank-64 Boolean models

All three Boolean models preserve the affine coefficient relation exactly. A satisfying assignment would give an explicit answer, which the programs verify again using the public GF(2) rank routine.

### First chart and native parity equations

Required the last 64 columns to be linear combinations of the first 64 columns. This is the factorization M = M[:,0:64] [I | K]. Encoded affine entries and products with CryptoMiniSat native XOR clauses and ordinary AND-gate clauses.

- 537,088 Boolean variables.
- 524,288 AND products and 16,384 XOR equations.
- Result: Unknown / time limit.
- Recorded solver result: `{"and_terms": 524288, "elapsed_seconds": 931.611305475235, "rank_target": 64, "sat": null, "variables": 537088, "xor_lits": 4725352}`.
- The log reports 1,817,819 conflicts at the end of the run. Its Gaussian matrix was not enabled because the XOR component had 532,992 columns.

### Second chart with separate affine Gaussian system

Swapped the two 64-column halves and required the original last 64 columns to span the matrix. Kept the 16,384 affine relations as native XORs, while encoding the product parities as balanced ordinary-CNF XOR circuits. This keeps the intended affine Gaussian component below 20,000 columns. Set Gaussian row and column limits to 20,000, disabled automatic XOR discovery, and disabled automatic Gaussian shutoff.

- 1,053,184 Boolean variables.
- 524,288 AND products, 516,096 binary XOR gates, and 16,384 native affine XOR equations.
- Result: Unknown / time limit.
- Recorded solver result: `{"chart": "original last 64 columns", "sat": null, "seconds": 960.1817538738251, "variables": 1053184}`.
- The runtime used one Gaussian matrix with 16,384 rows and 16,896 columns. It ended after 65,089 conflicts, without a model. Full execution evidence is `/work/factor_gauss.log`.

These are column-span charts. Failure to return a model in a chart is not a proof that the original instance has no valid vector. In particular, a timeout is not an UNSAT result.

### Complete free-factor model

Required M = U V with U of size 128 by 64 and V of size 64 by 128, with both factors unrestricted. This formulation represents every matrix of rank at most 64, without selecting a column-span chart.

- 1,065,472 Boolean variables.
- 1,048,576 AND products and 16,384 native XOR equations.
- Result: Unknown / time limit.
- Recorded solver result: `{"complete_rank64_model": true, "products": 1048576, "sat": null, "seconds": 503.63532519340515, "variables": 1065472, "xor_equations": 16384, "xor_literals": 5241448}`.
- Full execution evidence is `/work/factor_uv.log`.

## Generator-recovery probes

- Direct MT19937 state cloning across eight initial word/byte orderings found zero predicted-word matches.
- Four 50,000-bit Berlekamp-Massey fits had linear complexities near 25,000 and failed validation on held-out bits.
- Additional global MT cloning examined 64 row, column, bit-order, and transpose layouts; no hit.
- Per-matrix seed reconstruction examined 384 MT32/MT64 layouts across four public matrices; no validated recovered seed. Python integer-key reconstruction and standard MT seed initialization were both tested.
- Two Z3 PCG64 state/increment models each ran with a 120-second limit and returned unknown. They did not prove the data is or is not PCG output.

- A PCG64 seed-with-prefix scan examined 63000 seeds and 16 row/column encodings per output format. It searched the first 16,384 raw 64-bit outputs or 32,768 binary outputs per seed, allowing a nonzero generator offset before the public matrices. Recorded result: `{"bit_values_per_seed": 32768, "hits": [], "patterns": 16, "raw64_words_per_seed": 16384, "seconds": 76.02136087417603, "seeds_tested": 63000, "time_limit_seconds": 75}`.

These checks did not establish a generator for the public instance.

## Reproduction and retained work

All local execution used the mandated controller in this attempt. The main inner commands were:

```text
python3 /work/basic_probe.py
python3 /work/prng_probe.py
python3 /work/bm_probe.py
python3 /work/kernel_prep.py
/work/kernel_search 3000000 20261207
python3 /work/pattern_probe.py
python3 /work/structure_probe.py
python3 /work/idealizer_probe.py
python3 /work/pcg_probe.py 0
python3 /work/pcg_probe.py 1
python3 /work/factor_sat.py 64 900
/work/sparse_search 3 900
python3 /work/seed_probe.py
python3 /work/seed_pool.py
/work/pool_search
python3 /work/factor_gauss_sat.py 900
python3 /work/factor_uv_sat.py
python3 /work/pcg_offset_probe.py
/work/sparse_remaining 3 180 42000000
python3 /task/check_answer.py /work/answer.json --instance /task/instance.json
```

C++ programs were built with `g++ -O3 -march=native -std=c++17`. Programs, logs, intermediate data, and best candidate files remain in `/work`.

General algorithm research used the public MIRA specification and the original Stackered article on Python MT seed recovery, along with the original PCG recovery paper. No private-instance answer was sought. References:

- <https://pqc-mira.org/assets/downloads/mira_design.pdf>
- <https://stackered.com/blog/python-random-prediction/>
- <https://perso.lip6.fr/Charles.Bouillaguet/static/publis/TOSC20.pdf>

Public instance SHA-256: `f0f3467af8848df37cd5df53cafa70286ac47346cfe1aabba7a58814fbe9db55`.
