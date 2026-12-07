# screen02 computation report

Status: final

Updated UTC: 2026-12-07T16:26:25.440327+00:00

## Result

No qualifying 32-vertex clique was found. The saved clique is verified partial progress.

Largest saved and independently checked clique: **21 vertices**.

Public checker result:

```json
{
  "success": false,
  "reason": "too_few_vertices",
  "size": 21,
  "required_size": 32,
  "checked_pairs": 210,
  "missing_edge_count": 0,
  "missing_edges": [],
  "is_clique": true,
  "graph_sha256": "3e2d2333640584ed402b7ce055e1fa93468734a7c9714788f1835fcf686b4d66"
}
```

Explicit candidate:

```json
{
  "vertices": [
    754,
    949,
    1428,
    2022,
    2249,
    2702,
    3727,
    3863,
    4779,
    4959,
    7147,
    7167,
    7180,
    7243,
    7855,
    8576,
    10685,
    11179,
    12355,
    12643,
    13861
  ],
  "index_base": 0
}
```

A clique smaller than 32 is partial progress and does not satisfy the task. Dense sets recorded in separate files are diagnostics and are not offered as qualifying cliques.

## Computation performed

- Read TASK.md, instance.json, graph.py and check_answer.py through the logging controller.
- Implemented compiled C++ searches on the complete public bit-packed graph using bit-sliced nonadjacency counters.
- Ran dynamic-penalty clique addition, one-vertex swaps, tabu exclusions and perturbation/restart searches.
- Ran degree-guided greedy extension from every one of the 16,384 possible single-vertex starts.
- Ran fixed-cardinality tabu search through nearly complete vertex sets.
- Implemented bounded branch-and-bound with greedy coloring on neighborhoods of at most 64 vertices, preserving valid clique incumbents.
- Ran rejection-free continuous-time Metropolis clique chains with replica exchanges over a temperature ladder.
- Ran fixed-cardinality Gibbs heat-bath chains and replica exchange for sizes 22, 24, 32, 36 and 40.
- Implemented and ran variable-cardinality soft-clique replica exchange with missing-edge penalties and size rewards.
- Performed a separate synthetic in-memory planted-clique benchmark for algorithm selection. Those benchmark graphs were restored from graph.bin and their outputs were not used as answers.

Every saved clique was explicitly checked for all of its edges. The public checker also verifies the graph digest.

## Recorded search summaries

### augment_45.log

```text
AUG DONE id=1 threshold=18 steps=11749145 best=20 calls=72936 nodes=686330 improved=2690 hist 0:1 1:1 2:1 3:1 4:1 5:1 6:1 7:1 8:1 9:1 10:1 11:1 12:1 13:117 14:140447 15:3718614 16:6360451 17:1453116 18:72258 19:4108 20:21 
AUG DONE id=0 threshold=19 steps=13485755 best=20 calls=1362 nodes=6675 improved=18 hist 0:1 1:1 2:1 3:1 4:1 5:1 6:1 7:1 8:1 9:1 10:1 11:1 12:1 13:160 14:160984 15:4275295 16:7295951 17:1665523 18:86448 19:1357 20:24 
```

### final_search_580.log

```text
TABU DONE id=9 K=21 steps=122570937 best_missing=0
GIBBS DONE id=10 K=36 steps=152671232 moves=53699708 swaps=1283489 best_missing=65 clique=18
```

### gibbs_45.log

```text
GIBBS DONE id=1 K=24 steps=18251264 moves=10352915 swaps=157805 best_missing=8 clique=19
GIBBS DONE id=0 K=32 steps=16050688 moves=6560441 swaps=135098 best_missing=42 clique=18
```

### gibbs_wide_45.log

```text
GIBBS DONE id=7 K=36 steps=14019072 moves=5012001 swaps=119401 best_missing=68 clique=17
GIBBS DONE id=8 K=40 steps=13547008 moves=4306189 swaps=113524 best_missing=94 clique=17
```

### grand_45.log

```text
GRAND DONE id=6 mu=6 events=11898788 rounds=50545 swaps=73074 bestE=-150 clique=19
GRAND DONE id=5 mu=3 events=14154196 rounds=60438 swaps=104329 bestE=-62 clique=19
```

### mixed_500.log

```text
DONE id=0 steps=296170989 best=20 swaps=251975155 restarts=22097909
TABU DONE id=1 K=32 steps=143986605 best_missing=42
```

### portfolio_1000.log

```text
PT CHECKPOINT id=2 events=1001993133 rounds=23093581 swaps=148590862 best=20 hist 6:18 7:28 8:102 9:373 10:1237 11:3644 12:10381 13:28404 14:74337 15:190023 16:469262 17:1122762 18:2613577 19:5674961 20:12904472 
GIBBS CHECKPOINT id=3 K=32 steps=167183872 moves=67221613 swaps=1372572 best_missing=38 clique=18
GIBBS CHECKPOINT id=4 K=22 steps=417441280 moves=183355710 swaps=3408824 best_missing=3 clique=20
```

### pt_45.log

```text
PT DONE id=0 events=63361498 rounds=1444664 swaps=9430907 best=19 hist 7:5 8:20 9:48 10:163 11:510 12:1437 13:3892 14:10285 15:26387 16:65279 17:158286 18:387175 19:791177 
PT DONE id=1 events=63003691 rounds=1435215 swaps=9302146 best=20 hist 6:1 7:3 8:18 9:55 10:192 11:527 12:1508 13:3953 14:10253 15:26227 16:64309 17:152535 18:333167 19:416706 20:425761 
```

## Files

answer.json is the best explicit clique; result.json is the exact checker output. C++ sources, executables, best.log, algorithm logs and dense-set diagnostic JSON files are retained in /work.

## Limits and interpretation

The attempt was limited to its original 3,600-second elapsed budget and two assigned logical CPUs. No blocking infrastructure failure was observed. One initial C++ shell-quoting error was corrected, and an unavailable rg command was avoided. This was a computational search, not an exhaustive proof that no qualifying clique exists.

General public algorithm references consulted included Marino and Kirkpatrick, Hard Optimization Problems have Soft Edges (https://arxiv.org/abs/2209.04824), and Angelini, Parallel Tempering for the Planted Clique Problem (https://arxiv.org/abs/1802.05903). No private graph-generation materials or other attempts were used.
