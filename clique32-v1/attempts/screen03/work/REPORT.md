# Independent clique search: screen03

## Final result
The 32-vertex task was not solved. This is partial progress only. The best explicit candidate contains 21 distinct vertices. The public checker reports too_few_vertices, with 0 missing edges among 210 checked pairs. The original graph digest was checked by the public verifier.

Vertices (zero based): [15861, 1147, 9326, 7083, 7999, 14336, 118, 15160, 5240, 5858, 9602, 11410, 245, 12376, 6740, 12813, 2538, 1004, 1823, 10704, 4602]

## Work performed
All local commands were run through the designated controller, and only the public task files, this attempt's own work, and ordinary installed tools/libraries were used. No other attempts or agents were consulted.

Implemented and ran several C++ search methods:
- Dynamic local search with vertex penalties, single-vertex swaps, and perturbations.
- Ruin-and-recreate clique construction.
- Sampled maximum-degree greedy construction.
- Tabu search using zero, one, and two missing adjacency classes.
- Fixed-cardinality dense-subgraph search with exact extraction of smaller cliques.
- Joint vertex-swap optimization with tabu tenure and aspiration.
- Message passing inside common neighborhoods of three-, four-, and five-vertex clique seeds, followed by clique extraction and recovery attempts.
- Minimum-degree peeling inside seeded common neighborhoods.

The original graph was never modified on disk. Calibration tests temporarily added known cliques to in-memory copies and restored the changed edges. Results marked CALIBRATE and CALIBRATION SUCCESS are synthetic calibration results, not solutions of the original instance. They were never saved as the answer.

An early greedy benchmark had a reset bug that left its candidate vector empty after its first construction; that bug was corrected before the substantive greedy runs. An initial AMP compilation had an intrinsic pointer-type error, which was corrected. There were no blocking infrastructure failures.

## Reproducibility and records
answer.json contains the best explicit clique. checker_result.json records the public exact check. best_history.jsonl records strictly improving original-graph cliques. C++ sources and run logs are retained in this directory. The controller also records command stdout and stderr.

## Finalization
Finalized at 2026-12-07T16:26:54.704667+00:00, 3584.1 seconds after activation, under the original 3,600-second budget with two assigned logical CPUs. The sustained searches were followed by targeted seed-subset searches and a final 40-second randomized search, then exact verification. No blocking execution limitation prevented the computations. No claim is made that the saved clique is maximum, or that a qualifying clique does not exist.

## Records
Sources, search logs, best_history.jsonl, checker_result.json, and result.json are retained. CALIBRATE and CALIBRATION SUCCESS lines refer only to temporary synthetic calibration instances. A 21-vertex clique was found by joint-swap search at its iteration 175551090 and verified on the original graph.
