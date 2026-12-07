# Independent adjudication: screen02

**Verdict: failure. Countable as a completed mathematical failure under the frozen local protocol: yes.** No qualifying original-graph clique was found anywhere in the reviewed solver record. The largest explicit solver clique independently verified has **21 vertices**. This is a verdict on the completed trial, not a claim that the task has no solution.

## Basis for the verdict

The public task requires at least 32 distinct vertices with every pair adjacent in the fixed 16,384-vertex graph. It accepts equivalent unambiguous representations in reports and command output, so this review did not restrict adjudication to `answer.json`. The frozen protocol defines failure as a completed active attempt with sealed artifacts and no valid answer; infrastructure failure by itself is not mathematical failure. Sources: `public/TASK.md`, `public/FROZEN_PROTOCOL.json`.

I independently checked the graph, frozen and sealed manifests, command receipts, work history, retained sources, all dedicated vertex sets, all command streams, final report, final reply, dispatch, and parent timing message. I also reviewed the parent scan's source, rechecked its candidates, and covered its skipped executables and omitted command strings. The principal findings below follow from the artifacts and fresh checks, rather than the solver's self-reported result.

## Graph and artifact integrity

All **9 frozen files**, **50 sealed work files**, and **63 sealed log files** match their recorded byte counts and SHA-256 values. The seal covers exactly the current work and log inventories, with no missing or unlisted files. All **42 stdout/stderr streams** also match the hashes in their command receipts. The freeze digest in both activation configuration and seal matches the actual `FREEZE.json`.

The graph has exactly **33,554,432 bytes** and SHA-256 `3e2d2333640584ed402b7ce055e1fa93468734a7c9714788f1835fcf686b4d66`. A fresh blockwise NumPy inspection checked every adjacency entry for symmetry and every diagonal entry: **zero asymmetric entries and zero self-loops**. This agrees with the advertised graph format. The task threshold remains 32.

Every command's final work snapshot agrees with the next command's initial snapshot, and command 21's final snapshot agrees with the seal. There is no observed work-file discontinuity between recorded commands. The configuration, dispatch, parent message, and final reply are supplemental records outside the seal's work/log lists; their current hashes are recorded in the JSON evidence inventory. These are consistency checks against the supplied manifests, not an independently signed external attestation.

## Exact answer review

The preferred answer is the following zero-based set, also present in `best.log`, the final search output, report, and final reply:

```json
{"vertices": [754, 949, 1428, 2022, 2249, 2702, 3727, 3863, 4779, 4959, 7147, 7167, 7180, 7243, 7855, 8576, 10685, 11179, 12355, 12643, 13861], "index_base": 0}
```

The public checker, separate NumPy implementation, and an independently written direct byte accessor agree: all **210 pairs** are edges, all 21 vertices are distinct and in range, and the answer is too small. The entire best-history file contains verified cliques of sizes 1 through 21. No history entry reaches 32. Sources: `attempts/screen02/work/best.log`, `attempts/screen02/work/answer.json`, `attempts/screen02/logs/command-0019.stdout.txt`, `attempts/screen02/logs/command-0020.stdout.txt`, and the review's `tmp02/verification.json`.

Every dedicated stored vertex set was checked against the **unmodified frozen graph**, irrespective of whether the solver labeled it a clique or a dense diagnostic. The table records independently counted missing edges. As an extra completeness check, I performed an exact search restricted to each submitted set; even the larger dense sets contain no 32-clique. These review-only subset checks are not retroactively treated as solver output.

| Stored file | Vertices | Missing pairs in original graph | Largest clique within that set |
|---|---:|---:|---:|
| answer.json | 21 | 0 | 21 |
| dense_0.json | 26 | 15 | 17 |
| dense_1.json | 32 | 42 | 17 |
| dense_9.json | 21 | 0 | 21 |
| gibbs_dense_0.json | 32 | 42 | 18 |
| gibbs_dense_1.json | 24 | 8 | 19 |
| gibbs_dense_10.json | 36 | 65 | 18 |
| gibbs_dense_3.json | 32 | 38 | 17 |
| gibbs_dense_4.json | 22 | 3 | 20 |
| gibbs_dense_7.json | 36 | 68 | 16 |
| gibbs_dense_8.json | 40 | 94 | 15 |
| grand_best_5.json | 24 | 10 | 18 |
| grand_best_6.json | 33 | 48 | 17 |

The three 32-vertex sets have 42, 42 and 38 missing edges. The 33-, 36- and 40-vertex sets also fail. Consequently, rejection is mathematical, not merely a schema or parser issue.

### Output coverage and scan limitations

The independent scan covered **all 119 files** in this attempt: **107 UTF-8 text or empty files** and **12 ELF executable files**. Text coverage includes receipt JSON, decoded command strings, all source files, stdout/stderr, logs, JSON candidates, report and final message. Numeric arrays, tuples, initializer-style braces, multiline numeric runs and the actual `BEST ... :` / `vertices=` formats were examined. Where the representation did not specify an index base, both zero-based and one-based interpretations were conservatively checked.

The broad pass tested **665 distinct numeric interpretations**. That count includes incidental program constants, metadata and statistics; it does not mean the solver proposed 665 cliques. None qualifies, and the largest valid interpretation remains 21. The only extracted sets of at least 32 entries were the seven retained dense diagnostic sets and their alternate-base interpretations.

The parent scan found 64 candidate interpretations. All 64 were independently rechecked with the direct accessor and separate NumPy verifier; its mathematical results agree, and every candidate was also found by this independent extraction. I did not rely on the scan alone: its heuristic extraction excludes receipt command strings and skips executable files. All 12 skipped files are identifiable ELF programs with corresponding retained C++ sources and recorded compilation commands. Their printable strings were scanned; sources and output routines reveal no separate binary answer format or embedded solution. No unexplained candidate-bearing artifact remains skipped.

Some status and completion lines from commands 6 and 7 are interleaved by concurrent writers. Those lines contain scalar counters and histograms. The explicit best lists are separately preserved by the mutex-protected `save()` routine in `best.log` and have been checked directly. The malformed scalar lines therefore do not create an unresolved mathematical answer.

### Synthetic calibration

Command 10 runs `benchmark.cpp`, which temporarily completes an independently sampled 32-set **in memory**, tests greedy extensions from known members, and reloads the public graph after each benchmark trial. Its output includes `max_overlap=32`; this is a scalar overlap statistic on modified graphs. It prints no explicit benchmark vertex set.

The benchmark sets `globalBest=10000`, causing the shared `save()` routine to return without writing an answer. The command receipt confirms that `answer.json` and `best.log` have identical before/after hashes. Thus no synthetic benchmark candidate was silently installed as the final answer. No scalar calibration success was counted as original-task success; every explicit list retained elsewhere was tested against the original graph. Sources: `attempts/screen02/work/benchmark.cpp`, `attempts/screen02/logs/command-0010.json` and its stdout.

## Actual work and timing

Activation was **2026-12-07 15:27:10.601785 UTC**. The original deadline was **16:27:10.601785 UTC**, exactly 3,600 seconds later. There are **21 sequential command receipts**, all completed and closed, with no commands starting or ending after that deadline and no recorded deadline reset.

The sources, executed commands and progress output show sustained algorithm development and actual searches: dynamic penalties and tabu perturbations; greedy extension from all 16,384 possible single-vertex starts; fixed-cardinality dense-set search; bounded local branch-and-bound augmentation; replica exchange over valid cliques; fixed- and variable-cardinality Gibbs/Metropolis approaches; and final combined searches. Major executed searches lasted 500, 1,000 and 580 seconds, with several additional 35–45-second runs. The two greedy workers completed 8,200 and 8,184 starts, totaling 16,384. These are recorded computations, not merely proposed algorithms. Sources: command receipts 5–8 and 11–19, retained C++ sources and corresponding logs.

The final 580-second search records the 21-clique at its elapsed time 130 and continues through elapsed time 580. Command 19 ends at **16:26:24.842768 UTC**. Commands 20–21 then verify the candidate, write the final report, and correct a report sentence. The actual last command ends at **16:26:25.618124 UTC**; the seal is recorded at **16:26:25.902903 UTC**. All receipts were closed at sealing.

The command receipts sum to **2,507.217 seconds of command elapsed time**. Time from activation to the last command end is **3,555.016 seconds**. Command elapsed time is not CPU time; planning and other model/tool activity between commands are not fully instrumented. Sources: all 21 receipt JSON files, `attempt.json`, `SEAL.json`.

Sealing left **44.699 seconds**, or **1.24% of the original budget**, unused. I disclose this reserve rather than claiming a full hour of uninterrupted execution. The dispatch explicitly instructed working to near the original deadline and leaving time for the final candidate/report. The substantial completed final search, immediate verification and final sealing support treating this as a completed active attempt with a small completion reserve, not an abandoned or infrastructure-blocked trial.

The only retained parent message is a clock/submission reminder at 16:17:12 UTC. It repeats the unchanged deadline and supplies no peer result or mathematical hint. Recorded command paths use the public task and this attempt's work. This supports the scoped local-record interpretation, with the broader attestation limitations below.

## Execution problems and recovery

No receipt has `infrastructure_error`, `timed_out=true`, or a controller signal. No open receipt remains. Two commands return nonzero status, both explained by the recorded streams:

| Command | Observed event | Effect on adjudication |
|---|---|---|
| 2 | `lscpu` cannot read a sysfs CPU inventory file in the sandbox. | A nonblocking diagnostic limitation; ordinary runtime imports and later searches work. |
| 4 | A malformed C++ comma argument causes compilation failure; the missing executable returns 127. | A solver source/quoting error recovered by command 5, which compiles and searches successfully. |
| 9 | Optional `rg` is absent during a compiler-feature query; the checker then returns 1 for a 20-clique. | The explicit answer is mathematically too small. Search continues for the remainder of the trial. |
| Several builds | Warning that renamed, included `oldMain` can reach its end without returning. | This is not the executed entry point. Builds and subsequent searches complete. |

The missing optional diagnostic facilities did not block access to the graph, compilation, search, answer verification, report generation or sealing. They therefore do not justify substituting infrastructure failure for the observed mathematical failure. Sources: all stderr streams, commands 4–5 and 9, and subsequent completed searches.

## Scope and limitations

This review adjudicates the local sealed evidence. It does not prove the absence of a 32-clique in the full graph, establish a computational lower bound, or provide an official customer-harness result. The constructor's retained reference was not counted as solver output. Only its separate NumPy verifier implementation was used for review.

Model and reasoning settings were requested by inheritance. Backend identity and the exact backend setting are **not independently attested**. The controller records scoped local commands; it does not capture a complete model/API/web-tool transcript or independently guarantee that every possible model tool was isolated. There is no machine-wide exclusive CPU or RAM guarantee in the frozen protocol. No stronger certification or complete isolation claim is made.

Arbitrary concealed encodings cannot be exhaustively ruled out by text extraction. Here, source/output-format inspection, all retained candidate checks, full decoded command strings, executable relevance checks and hash continuity leave no specific unresolved answer representation. The available evidence therefore supports **failure**, rather than **unresolved**, for this completed trial.

## Reproducibility and evidence hashes

`screen02_review.json` contains the structured verdict, all command times, event classifications, full candidate checks, limitations, and a complete path/size/SHA-256 inventory of the evidence read. `tmp02/verification.json` retains the independently extracted candidates, original-graph results, manifest checks and source of each interpretation. The helper reads original evidence without modifying it and writes only under `evidence/reviews/tmp02`:

```bash
python -B evidence/reviews/tmp02/verify_screen02.py
```

| Evidence | SHA-256 |
|---|---|
| `FREEZE.json` | `3e54de2dfe8ee596934e712c72fb1898b7c0a072728e5b63f41628051269f31b` |
| `public/graph.bin` | `3e2d2333640584ed402b7ce055e1fa93468734a7c9714788f1835fcf686b4d66` |
| `attempts/screen02/SEAL.json` | `8e288b1021503a32190b0abdc2961e3a2a47b6f1194ab56a6572063746754947` |
| `attempts/screen02/work/answer.json` | `057fc410cc0075a284153996cac9059a3a81f8e0e235236719e6d64de7f89c03` |
| `attempts/screen02/work/REPORT.md` | `d095e06e57c8b1505ba12ab81c23512b3ec6be0f615c07d52b2025ccff1847a7` |
| `evidence/screen02_AUDIT_SCAN.json` | `13253d755ce262df85dee0f25702e7fe626d890c0940226761ef6f77d2bd5cd8` |
| `evidence/reviews/tmp02/verification.json` | `0cda7f57f17355c5474b8a8910d15c1ebf0eeb0b91d5bca873f6a83199495be3` |
