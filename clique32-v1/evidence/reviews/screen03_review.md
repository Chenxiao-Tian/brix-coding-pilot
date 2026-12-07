# Independent adjudication: screen03

## Verdict

**Failure, countable as a mathematical failure under the frozen protocol.** No explicit clique of at least 32 vertices was found in the reviewed solver artifacts or recorded outputs. The largest verified solver clique contains **21 vertices**. The attempt completed sustained active work near its original deadline; no blocking infrastructure failure explains its termination.

This conclusion applies to this bounded attempt on `brix-explicit-graph-clique32-v1.0`. It does not claim that 21 is the graph maximum, or that a qualifying clique does not exist. The task accepts any qualifying clique, so the review did not require recovery of a particular planted set.

## Mathematical result

The final answer, final message, report, result, improvement history, and command 17 output agree on this zero-based clique:

```json
{"vertices":[15861,1147,9326,7083,7999,14336,118,15160,5240,5858,9602,11410,245,12376,6740,12813,2538,1004,1823,10704,4602],"index_base":0}
```

I checked all 210 unordered pairs against the frozen graph. The direct byte lookup, a fully unpacked NumPy adjacency matrix, the public exact checker, and `private/independent_verify.py` agree: 21 distinct in-range vertices, zero missing edges, and no success because the minimum size is 32. The final answer is a correct smaller clique rather than a syntax or verifier failure.

The best clique is independently present in `work/joint_final.log` and command 17's stdout at iteration **175,551,090**, approximately **596.52 seconds** into that search. `work/best_history.jsonl` contains 20 improving original-graph clique records, from sizes 2 through 21. The final randomized search and subsequent exact verification did not improve it. These findings are recorded in `tmp03/independent_checks.json` and the machine-readable review.

## Search for any qualifying output

Review covered all **102 files** in the attempt directory: the preferred answer, final report/message, result and checker result, all improvement and run logs, all 19 command receipts and 38 streams, retained C++ sources, executable classifications/printable strings, dispatch, and parent message.

The parent's automated scan had 44 numeric candidate interpretations and skipped eight executables plus the empty answer lock. I independently rehashed and reviewed those omissions. The eight files are ELF search executables with corresponding retained C++ source and build receipts; the lock contains no bytes. I also scanned every receipt's decoded command/script contents, which the parent scanner does not include in its candidate search. Contextual source review identifies the solver's answer and history writers, normal progress output, and separate synthetic-calibration output.

A broader independent extraction recovered all 44 of the parent's interpretations and 26 additional small interpretations from source initializers, counters, and comma-formatted prose. Those 70 interpretations are a conservative scan set, not a claim that the solver submitted 70 candidates. All were checked with the direct reader, full NumPy adjacency, public checker, and separate NumPy verifier; the results agree. No qualifying set appears. The largest real solver output remains the 21-clique.

### Synthetic calibration claims

The `CALIBRATE` and `CALIBRATION SUCCESS` lines require contextual review because they include size-32 claims. The recorded C++ code temporarily completes random 32-vertex sets in memory, runs with `dosave=false`, and then removes the added edges. The disk graph is read-only. The calibration logs report sizes and overlap counts, not explicit 32-vertex answer lists.

Every calibration report at size 32 has `overlap=32`. All recorded calibration invocations use seed **98,923,423**, yielding the same 20 plant sets. As an additional check, I independently reproduced those sets using the documented SplitMix64-style generator and tested them against the unchanged original graph. **Every one fails: between 221 and 270 of its 496 pairs are missing edges.** Public and separate NumPy verification agree. Consequently none of these calibration successes can be treated as an original-instance solution. The reconstructed vertex lists and exact missing-edge counts are retained in `tmp03/independent_checks.json`; they are review reconstructions, not newly found solver outputs.

## Frozen graph and sealed integrity

The graph has the specified **16,384 vertices**, **2,048 bytes per row**, and **33,554,432 bytes**. Independent unpacking confirms symmetry, a zero diagonal, and 67,106,584 undirected edges. Its SHA-256 matches `instance.json` and the frozen manifest:

`3e2d2333640584ed402b7ce055e1fa93468734a7c9714788f1835fcf686b4d66`

The following checks all pass:

| Integrity check | Result |
|---|---:|
| Frozen manifest entries | 9 / 9 match |
| Sealed work files | 39 / 39 match |
| Sealed log files | 57 / 57 match |
| Receipt stdout/stderr size and digest checks | 38 / 38 match |
| Command `work_before` compared with previous `work_after` | 19 / 19 match |
| Final work snapshot compared with seal | Match |
| Missing or unlisted files in work/logs | None |
| Attempt/seal links to the same freeze digest | Match |

The freeze digest is `3e54de2dfe8ee596934e712c72fb1898b7c0a072728e5b63f41628051269f31b`; the seal's current digest is `52ce538553076f1b4c4dc2e4f634342f0cf95d8c293e4c1199805454a5467a63`. `SEAL.json` covers work and logs. Dispatch, configuration, parent message, and final message are supplemental metadata outside that seal; their current hashes are retained separately. Exact paths, byte counts, and SHA-256 values are in the JSON review and detailed checks.

## Completion, original clock, and actual work

| Event or measure | Observed value |
|---|---|
| Original activation | 2026-12-07 15:27:10.643979 UTC |
| Original budget | 3,600 seconds |
| Original deadline | 2026-12-07 16:27:10.643979 UTC |
| Last result write | 2026-12-07 16:26:54.704667 UTC |
| Actual last command end | **2026-12-07 16:26:54.877777 UTC** |
| Elapsed activation to last command end | **3,584.233819 seconds** |
| Time remaining at last command end | 15.766181 seconds |
| Seal time | 2026-12-07 16:26:57.720392 UTC |
| Recorded command count | 19 |
| Sum of recorded command elapsed durations | 2,260.073459 seconds |
| Unclosed receipts / timeouts / controller signals | 0 / 0 / 0 |
| Infrastructure-error receipt statuses | 0 |

Every receipt retains the original deadline and ends before it. The 3,600-second allowance includes planning, source generation, execution, and waits, so recorded command duration is not intended to equal elapsed trial duration or CPU time. Intercommand intervals are followed by substantial source development and changed algorithms. No solver-issued sleep/padding command was found. The final searches consist of a 700-second joint/peeling run, targeted seed-subset work, and a final 40-second randomized run, followed by verification and sealing. These records support completion of a genuine active attempt near its original deadline.

Source and output evidence shows dynamic local search, ruin-and-recreate, sampled greedy construction, tabu search, dense-subgraph optimization with exact clique extraction, joint swaps, seeded message passing, minimum-degree peeling, and final seed-subset searches. The configured affinity is logical CPUs 4 and 5; host CPU and memory resources are shared.

## Errors and infrastructure assessment

There is one nonblocking environment diagnostic: command 2's `lscpu` could not read `/sys/devices/system/cpu/possible` inside the scoped sandbox. The graph reader, compiler, and long-running computations subsequently worked. This diagnostic did not block the attempt.

There are ordinary solver bugs. The first greedy benchmark retained an empty candidate vector after its first construction; command 5 repaired it and ran 300 seconds of corrected search. The initial AMP compilation in command 10 used an invalid intrinsic pointer cast; command 11 corrected it. Command 10's receipt exit code is zero because its last `cat` succeeded, so the raw stderr and `amp_run1.log` were essential to identify the failed build and invocation. Repeated warnings concern the renamed `first_main` function and did not prevent the successful builds/runs.

Commands 6 and 18 have exit code 1 because the public checker normally rejects valid cliques smaller than 32. Command 19 captures that same expected checker result while its wrapper completes with exit 0. These are exact mathematical rejections, not platform failures. No timeout, controller interruption, unclosed command, or blocking runtime failure appears in the receipts or reviewed outputs.

The retained parent message is limited to original-clock and submission reminders. It supplies no candidate, algorithm, constructor information, or peer outcome.

## Limits of this adjudication

The requested model and reasoning setting were inherited; backend identity and exact backend behavior are not independently attested. Fresh contexts and scoped two-CPU command isolation are configured and supported by the retained dispatch/controller records, but the records are not a complete audit of all model-side tools, hidden reasoning, or backend API behavior. In particular, planning between commands is inferred from the code subsequently submitted.

Candidate extraction is heuristic. Manual source and output review addressed the observed formats and the parent's skipped files; this is not an exhaustive decoding of arbitrary undocumented binary encodings or unsaved internal search state. File hashes establish consistency with the supplied manifests, not independent timestamp or backend attestation. Shared host resources have no exclusive CPU or RAM guarantee.

This review establishes neither an official customer harness certification nor a formal customer pass@3 result. The private constructor reference was not treated as solver output. The verdict is narrowly that **screen03 completed the authorized bounded attempt and did not produce an explicit qualifying answer in the reviewed record**.

## Review deliverables

- `evidence/reviews/screen03_review.json`: adjudication, timing, error classification, evidence paths and hashes.
- `evidence/reviews/screen03_review.md`: this narrative review.
- `evidence/reviews/tmp03/independent_checks.json`: full integrity checks, file inventory, candidate provenance, and calibration reconstructions.
- `evidence/reviews/tmp03/independent_review_checks.py`: read-only review-check implementation.
