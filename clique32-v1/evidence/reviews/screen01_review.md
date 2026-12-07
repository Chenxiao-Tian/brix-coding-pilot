# Independent adjudication: screen01

## Verdict

**Failure under the frozen local trial protocol; countable as one completed mathematical failure.** No qualifying explicit clique of at least 32 vertices was found in the retained solver outputs. The largest independently verified solver clique has **20 vertices**. This conclusion is based on the actual completed work and exact candidate checks. The final report errors are separate bookkeeping events and are not themselves scored as a mathematical failure.

This verdict does not certify an official customer harness result, establish a general computational lower bound, or claim that the graph has no 32-clique. Any qualifying clique would have been accepted. The constructor's retained witness was not read or counted as solver output.

## Exact mathematical result

The final answer is the following zero-based list:

```json
{"vertices":[3832,8846,885,1385,10073,16353,7835,6641,652,10730,4410,3931,15807,18,12182,11859,11158,15828,12551,14235],"index_base":0}
```

Reexecution of the public checker verified all **190 pairs**, found **zero missing edges**, and returned `too_few_vertices`, with `success: false`. Reexecution of the independent NumPy checker agreed. A separate reviewer implementation using integer bitset rows and NumPy unpacking also agreed. All verification used the original frozen graph, SHA-256 `3e2d2333640584ed402b7ce055e1fa93468734a7c9714788f1835fcf686b4d66`.

The review inspected all 117 nonbinary work/output/supplementary text files, all 21 decoded command scripts, the final reply, and all candidate interpretations from the parent's scan. Thirteen executable files were identified as ELF programs with retained corresponding C++ source and recorded compile/run commands. The union of the reviewer's 165 extracted interpretations and the parent's 270 interpretations contained **279 distinct vertex-set interpretations**. None qualified.

The only extracted lists with at least 32 distinct entries were the diagnostic list of 40 highest-degree vertices and its alternative one-based interpretation. They had respectively **357** and **374** missing edges among 780 pairs. They are not cliques. A generic parser's treatment of a statistical output as a candidate does not change this exact result.

### Additional formats omitted or misread by the generic scan

The generic scan excluded `.cliques` files by extension and treated the leading size in integer-only pool lines as an additional vertex. This review read the corresponding source and decoded the size prefix correctly:

| File in `attempts/screen01/work/` | Rows | Verified row sizes | Result |
| --- | ---: | --- | --- |
| `answer_pt_core0.json.cliques` | 10 | 20 each | All true cliques |
| `answer_pt_core1.json.cliques` | 5 | 20 each | All true cliques |
| `polish_pool.txt` | 11 | 20 each | All true cliques |
| `seed_cliques.txt` | 9 | Three of size 20, six of size 19 | All true cliques |

All **35 rows** were checked on the frozen graph. They represent 17 distinct vertex sets, including **11 distinct size-20 cliques**. Eight distinct true size-20 cliques were absent from the generic scan's extracted candidate set. The correction improves the evidence record but does not change the verdict.

The four `.progress` files contain single integer search cursors: 4,875, 192, 1,703, and 4,510. The retained `amp_scan.cpp` and `amp_bayes.cpp` read and write them as resumed root offsets, so they do not encode vertex lists. All 19 distinct historical answer-file hashes in command snapshots could be matched to retained candidate content or a current answer file. There is no unexplained earlier answer version that could conceal a qualifying output.

### Synthetic calibration

The `amp` variants have explicit simulation branches. Those branches complete a test set only in temporary `mat` or `bits` neighborhood arrays, while the global adjacency `a` remains the original graph. Their logs contain `SIM` overlap counts and `SIMDONE` totals, rather than explicit original-graph clique solutions. The source branches that save candidate cliques check original adjacency. No synthetic calibration result was credited as a solution. All extracted lists, regardless of origin, were independently checked on the original graph.

## Timing, work, and completion

| Item | Observed value |
| --- | --- |
| Original budget | 3,600 elapsed seconds |
| Activation | 2026-12-07 15:27:10.564134 UTC |
| Original deadline | 2026-12-07 16:27:10.564134 UTC |
| Last recorded command end | 2026-12-07 16:26:51.919491 UTC |
| Time left when last command ended | 18.644619 seconds |
| Activation through last command end | 3,581.355381 seconds |
| Sum of recorded command execution intervals | 2,144.737090 seconds |
| Seal | 2026-12-07 16:27:45.527121 UTC |
| Command receipts | 21 completed, zero unclosed |

The command records show substantial real computation and method development: randomized greedy search, branch-and-bound searches of common neighborhoods, fixed-size tabu search, bitset clique walks, parallel tempering, exact block Gibbs updates, seeded message-passing variants, and exact exchanges around the saved size-20 cliques. These are implemented and executed programs with changing progress logs and explicit candidates. The final two message-passing scans ran in command 21 before answer collection and verification. No recorded command contains sleep padding, and no admitted command began or ended after the original deadline.

Time between commands includes model planning and code preparation; the command recorder does not independently measure that reasoning. Nevertheless, the sustained sequence of development, computation, and final near-deadline work supports a completed active attempt. The original budget was not reset or extended. Post-deadline sealing is bookkeeping; the sealed work snapshot exactly matches the last pre-deadline snapshot.

The two retained parent messages provide a clock/submission reminder and, after the deadline, instructions to preserve existing work and seal. They provide no peer result, constructor information, or mathematical hint. Scoped command records show no private or other-attempt input. Full backend/tool isolation remains outside the independently attested scope.

## Infrastructure and report errors

**No blocking infrastructure failure was found.** The following events were explicitly considered:

1. **Command 7 reached its requested 55-second cap.** Its receipt has `timed_out: true`, exit code `-15`, and a completed status. Its final snapshot has an empty `exact_large.log` and no `answer_large.json`. Subsequent commands continued normally; command 9 revised and reran that method. This was an enforced algorithm-run limit.
2. **Commands 5, 18, and 20 exited with code 1 because the public checker rejected a size-20 answer.** Their stdout records the exact result. These are expected checker outcomes, not infrastructure exceptions.
3. **Command 21 could not find `rg`.** The error occurred after the final searches, answer collection, and `checker.json` write. It left `run_summary.txt` empty; the underlying individual logs remain available.
4. **The report-refresh Python code raised `NameError`.** It saved `result.json` at 16:26:51.887134 UTC and then evaluated an f-string containing `check.get(checked_pairs)` with an undefined unquoted identifier. Execution never reached the operation that would overwrite `REPORT.md`. Consequently, the report retains the earlier “Search is ongoing” sentence. The shell later printed the saved checker result and ended with code 0, so its exit code alone would hide these internal bookkeeping errors.
5. **A later rejected computation is solver-reported only.** `FINAL_MESSAGE.md` says the proposed command was rejected after the deadline and did not run. No separate durable rejection receipt, command text, or timestamp is available. The frozen controller's admission guard rejects late runs before child creation, and the retained admitted sequence ends at command 21. This review does not invent a missing receipt or count that reported rejection as mathematical failure.

The report is therefore a stale progress snapshot, while the attempt itself is complete. The preserved candidate, checker output, structured result, command receipts, and individual logs are sufficient for exact mathematical adjudication. None of the sealed artifacts was repaired during this review.

## Frozen and sealed integrity

All **9 frozen files**, **85 sealed work files**, and **63 sealed log files** match their recorded byte counts and SHA-256 values: **157 matching checks**. The freeze-manifest digest agrees with both `attempt.json` and `SEAL.json`. All 42 separately recorded stdout/stderr stream digests match. There are no additional unsealed files in the work/log directories.

All 20 adjacent command `work_after`/`work_before` snapshot links match. Command 21's `work_after` equals the sealed work manifest. These checks support continuity and confirm that the final errors did not leave a later unrecorded artifact replacement.

`DISPATCH.txt`, `PARENT_MESSAGES.jsonl`, and `FINAL_MESSAGE.md` are supplementary metadata outside the sealed work/log lists. Their current hashes, together with the current `attempt.json` and `SEAL.json` hashes, are included below and in the machine-readable review. Hash agreement is not external notarization or independent backend identity/timestamp attestation.

## Evidence and limits

The JSON companion contains all required verdict fields, the 21-command timeline, infrastructure-event classifications, the skipped-file dispositions, the 11 largest explicit cliques, candidate-verification coverage, and a full evidence hash inventory. The detailed independent scan and reproducible read-only scanner are retained under `evidence/reviews/tmp01/`.

Model and reasoning settings were inherited; backend identity is not independently attested. The attempt had no separately imposed numeric token cap, two assigned logical CPUs, and shared host memory. Full model/tool API traces are not exported. The reviewer did not reverse-engineer arbitrary binary payloads, but inspected the executable formats, corresponding source, command provenance, and all actual textual answer channels. No unresolved candidate representation or evidence of a blocking environment problem was identified.

The result is one locally adjudicated completed failure. It does not establish official customer certification, an overall pass-at-3 claim, impossibility of solving the instance, or the graph's maximum clique size.

### Key evidence hashes

| Evidence path relative to `clique32/` | SHA-256 |
| --- | --- |
| `FREEZE.json` | `3e54de2dfe8ee596934e712c72fb1898b7c0a072728e5b63f41628051269f31b` |
| `public/graph.bin` | `3e2d2333640584ed402b7ce055e1fa93468734a7c9714788f1835fcf686b4d66` |
| `public/FROZEN_PROTOCOL.json` | `c49d9cda6fd2a227534b6dbdf68a2d4272bf08d2169ed6ff933cc68442419558` |
| `attempts/screen01/SEAL.json` | `1e6586e43b5d85a51b0f8c3510b62da74c99727ac05f1ba7e3951b01d60c7aac` |
| `attempts/screen01/attempt.json` | `29163850fdde0cd0c5af72365c0b263d07396217c86daec56a29ed48b32d2234` |
| `attempts/screen01/DISPATCH.txt` | `836634c223094d9498b7eccda7ae34e045571424920a1247e39c65b9a356b8fe` |
| `attempts/screen01/PARENT_MESSAGES.jsonl` | `1113981eb1d6ba7eea4e17646bd5bc6c888aaac23185730ebfa6091fb235f979` |
| `attempts/screen01/FINAL_MESSAGE.md` | `c82e3e4f90cb04f5d5dc1914876874e0b814a5773a261f828c94e8b89c0501e4` |
| `attempts/screen01/work/answer.json` | `dc10d246d784daaf26d3aa3e7d817de9ea351a719cc8ade34ba08dd3673327a2` |
| `attempts/screen01/work/checker.json` | `9b58ef805430bfcd1dbca6ba6dd81eeb7c5d7d5c5cdd005b44c5e177b28669b3` |
| `attempts/screen01/work/result.json` | `268965a4b38889e060d29bcec7849e00229fd1029e3413ee939fb5c0593baf89` |
| `attempts/screen01/work/REPORT.md` | `2b4955ad672730a44ea8dedbd926816f2b792bc31e3dd7721ae70fe5340f026c` |
| `attempts/screen01/logs/command-0021.json` | `6fe263dc22e41b320440497d4354ccfa21d7261ce3668eea07427de614f4e3b0` |
| `attempts/screen01/logs/command-0021.stderr.txt` | `56fd82a1026d75651f2616067c356d3aeaf0c798f441bd6631818ee794483706` |
| `evidence/screen01_AUDIT_SCAN.json` | `a1a116528bccfaf4b738742abff939353219211423773e38ab8095b60cd60fef` |
| `evidence/reviews/tmp01/review_scan.py` | `b7c29c212135c1fa1d88cad23ef9fdb29e7e4bb41701bb645e818c55762fa843` |
| `evidence/reviews/tmp01/independent_scan.json` | `db105956cfabb9feae29955fe85e9c32ac0cba653b2fb01ee789aa4d3bc37f2c` |
