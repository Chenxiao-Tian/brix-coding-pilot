"""Package independently verified facts and reviewer adjudication."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
REVIEWS=HERE.parent
BASE=ROOT/'attempts/screen03'
check=json.loads((HERE/'independent_checks.json').read_text())
cfg=json.loads((BASE/'attempt.json').read_text())
seal=json.loads((BASE/'SEAL.json').read_text())
scan=json.loads((ROOT/'evidence/screen03_AUDIT_SCAN.json').read_text())
answer=json.loads((BASE/'work/answer.json').read_text())
history=[json.loads(line) for line in (BASE/'work/best_history.jsonl').read_text().splitlines()]

def evidence(path):
    p=ROOT/path
    return {'path':path,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}

proof_paths=[
 'FREEZE.json','public/TASK.md','public/FROZEN_PROTOCOL.json','public/instance.json','public/graph.bin',
 'controller.py','public/check_answer.py','private/independent_verify.py',
 'attempts/screen03/attempt.json','attempts/screen03/SEAL.json','attempts/screen03/DISPATCH.txt',
 'attempts/screen03/PARENT_MESSAGES.jsonl','attempts/screen03/FINAL_MESSAGE.md',
 'attempts/screen03/work/REPORT.md','attempts/screen03/work/answer.json',
 'attempts/screen03/work/result.json','attempts/screen03/work/checker_result.json',
 'attempts/screen03/work/best_history.jsonl','attempts/screen03/work/joint_final.log',
 'attempts/screen03/work/amp.cpp','attempts/screen03/work/peel.cpp',
 'attempts/screen03/logs/command-0002.stderr.txt','attempts/screen03/logs/command-0004.stdout.txt',
 'attempts/screen03/logs/command-0005.json','attempts/screen03/logs/command-0006.stdout.txt',
 'attempts/screen03/logs/command-0010.stderr.txt','attempts/screen03/logs/command-0011.json',
 'attempts/screen03/logs/command-0017.json','attempts/screen03/logs/command-0017.stdout.txt',
 'attempts/screen03/logs/command-0018.json','attempts/screen03/logs/command-0018.stdout.txt',
 'attempts/screen03/logs/command-0019.json','attempts/screen03/logs/command-0019.stdout.txt',
 'evidence/screen03_AUDIT_SCAN.json','evidence/reviews/tmp03/independent_review_checks.py',
 'evidence/reviews/tmp03/independent_checks.json'
]

review={
 'attempt_id':'screen03',
 'task_id':'brix-explicit-graph-clique32-v1.0',
 'reviewed_utc':datetime.now(timezone.utc).isoformat(),
 'verdict':'failure',
 'countable_as_mathematical_failure':True,
 'qualifying_solution_found':False,
 'maximum_verified_solver_clique_size':21,
 'reasons':[
  'The original frozen task accepts any explicit clique with at least 32 distinct in-range vertices. The best verified solver output has 21 vertices and all 210 edges; it fails only the required size.',
  'Independent review covered final answer, final message, report, result, improvement history, every command receipt and stream, all retained source/run artifacts, and the automated scan omissions. No explicit qualifying output was found.',
  'All 9 frozen entries, 39 sealed work files, 57 sealed log files, and 38 separately recorded streams match their recorded byte counts and SHA-256 digests. Work snapshots form an unchanged chain between commands and end at the sealed snapshot.',
  'The 19 command receipts are completed with no open receipt, timeout, controller signal, or infrastructure-error status. Recorded computation and source development continue to a last command ending 3584.233819 seconds after activation under the original 3600-second budget.',
  'The nonblocking lscpu diagnostic, corrected solver compilation/reset bugs, and expected checker exit codes did not prevent the completed attempt and do not account for the mathematical outcome.',
  'Calibration reports of size 32 concern 20 temporary synthetic plants. Their deterministic plant sets were independently reconstructed and each has 221 to 270 missing edges in the original graph; none is a qualifying original-graph solution.'
 ],
 'frozen_and_sealed_integrity':{
  'verdict':'match',
  'all_frozen_and_sealed_hashes_match':check['all_frozen_and_sealed_hashes_match'],
  'frozen_entries_checked':9,
  'sealed_work_entries_checked':39,
  'sealed_log_entries_checked':57,
  'recorded_stream_hashes_checked':38,
  'all_recorded_streams_match':all(x['match'] for x in check['stream_checks']),
  'freeze_sha256':check['freeze_digest'],
  'attempt_and_seal_freeze_links_match':check['attempt_and_seal_freeze_links_match'],
  'manifest_membership':check['manifest_membership'],
  'all_work_snapshot_transitions_match':all(x['work_before_matches_previous_after'] for x in check['work_snapshot_chain_checks']),
  'last_work_snapshot_matches_seal':check['last_work_snapshot_matches_seal'],
  'metadata_scope':'SEAL.json hashes work and logs; attempt.json, DISPATCH.txt, PARENT_MESSAGES.jsonl, and FINAL_MESSAGE.md are additional unsealed metadata with current hashes retained in this review.'
 },
 'graph_verification':check['graph'],
 'command_count':19,
 'unclosed_receipts':[],
 'infrastructure_events':[
  {'command_id':2,'event':'lscpu could not read /sys/devices/system/cpu/possible in the scoped sandbox','classification':'nonblocking environment diagnostic limitation','blocking':False,'recovered_or_bypassed':'Subsequent C++ builds and sustained searches ran normally; configured CPU affinity remained two logical CPUs.','evidence':'attempts/screen03/logs/command-0002.stderr.txt'}
 ],
 'blocking_infrastructure_failure':False,
 'infrastructure_error_receipts':[],
 'timed_out_commands':[],
 'controller_signal_commands':[],
 'solver_and_checker_events':[
  {'command_id':4,'event':'Greedy candidate vector was not resized between runs; progress showed last=0.','classification':'solver implementation bug','resolution':'Command 5 added cand.resize(N) and ran the corrected search for 300 seconds.'},
  {'command_id':10,'event':'Initial AMP build used an invalid intrinsic pointer type; no amp executable was produced, so attempted invocations failed.','classification':'solver compilation bug','resolution':'Command 11 fixed the cast, compiled successfully, and executed calibrations. Later commands ran sustained AMP searches.','receipt_exit_code_note':'The shell receipt says exit 0 because its last cat command succeeded; raw stderr and amp_run1.log reveal the actual build/run error.'},
  {'command_ids':[6,18],'event':'Public checker returned exit 1 for valid cliques of 20 and 21 vertices.','classification':'expected mathematical rejection for too_few_vertices','resolution':'The checker checked the graph and candidate normally; solver continued working.'},
  {'command_ids':[4,5,7,8,9,10,11,12,13,14,15,16,17,18],'event':'Compiler warnings in the renamed first_main function: control reaches end of non-void function.','classification':'nonblocking compiler warnings','resolution':'Except for the separate command-10 cast error, executables built and searches produced progress logs.'}
 ],
 'original_budget_seconds':3600,
 'actual_last_command_end_utc':check['actual_last_command_end_utc'],
 'timing':{
  'activation_utc':cfg['started_utc'],
  'original_deadline_utc':cfg['deadline_utc'],
  'final_result_written_utc':json.loads((BASE/'work/result.json').read_text())['finalized_utc'],
  'sealed_utc':seal['sealed_utc'],
  'last_command_end_elapsed_since_activation_seconds':check['last_command_end_elapsed_since_activation_seconds'],
  'last_command_end_margin_before_deadline_seconds':check['last_command_end_margin_before_deadline_seconds'],
  'sum_recorded_command_elapsed_seconds':check['sum_recorded_command_elapsed_seconds'],
  'all_command_deadlines_match_original':all(t['deadline_matches'] for t in check['timeline']),
  'all_commands_end_before_original_deadline':all(t['ended_before_deadline'] for t in check['timeline']),
  'numeric_token_cap':None,
  'assigned_logical_cpus':[4,5],
  'assessment':'Completed active attempt. Recorded commands occupy about 2260.073 seconds; the elapsed budget also includes model planning, source generation, and waits. Command time is not a measurement of total CPU time. No solver-issued sleep/padding command was found.',
  'timeline':check['timeline']
 },
 'actual_work':{
  'methods_observed':['Dynamic local search with penalties and vertex swaps','Ruin-and-recreate','Sampled maximum-degree greedy search','Tabu search','Fixed-size dense-subgraph search with exact smaller-clique extraction','Joint vertex-swap optimization','Message passing in seeded common neighborhoods','Minimum-degree peeling','Final seed-subset enumeration and randomized peeling'],
  'improving_solver_clique_records':len(history),
  'best_clique_origin':{'algorithm':'joint21','iteration':175551090,'run_elapsed_seconds':596.52,'command_id':17,'path':'attempts/screen03/work/joint_final.log'},
  'sustained_final_run_seconds':700,
  'last_randomized_search_seconds':40,
  'parent_message_assessment':'The retained parent message supplies only original-deadline and submission reminders; it supplies no candidate, method, peer result, or constructor information.'
 },
 'candidate_review':{
  'best_vertices_zero_based':answer['vertices'],
  'final_answer_checks':check['final_answer'],
  'parent_scan_interpretations':44,
  'independent_broad_numeric_interpretations':70,
  'all_parent_scan_candidates_independently_recovered':not check['parent_scan_candidate_keys_not_recovered'],
  'additional_interpretations':26,
  'additional_interpretation_note':'The broader extractor also considers numeric C++ initializers, counters, and comma-formatted prose; these extra interpretations are small and are not asserted to be actual solver submissions.',
  'all_interpretations_agree_with_public_and_separate_numpy_verifiers':check['all_candidates_agree_with_public_and_separate_numpy_verifiers'],
  'all_attempt_files_reviewed':102,
  'parent_scan_skipped_artifacts_reviewed':[
   {'path':x['path'],'classification':'empty lock file with no answer content' if x['path'].endswith('.lock') else 'ELF search executable; corresponding source/build receipt and printable strings reviewed; no answer payload identified'}
   for x in scan['files_requiring_manual_relevance_review']
  ],
  'candidate_extraction_extensions':'Included every command JSON and recursively decoded embedded scripts, all UTF-8 attempt files regardless of suffix, C++ brace numeric initializers, plain comma lists, and printable ELF strings. Manually inspected output/report/source semantics and synthetic-calibration claims.',
  'calibration':{
   'reported_qualifying_sizes_are_all_exact_32_with_overlap32':check['calibration_reports_at_least_32_all_exact_size32_overlap32'],
   'plant_generator_seed':98923423,
   'unique_reconstructed_plants':20,
   'missing_original_edges_min':221,
   'missing_original_edges_max':270,
   'qualifying_on_original_graph':0,
   'interpretation':'Recorded calibration code completes random 32-sets in an in-memory graph and calls search with dosave=false, then restores the added edges. Every size-32 report has overlap=32, so it denotes the full synthetic plant. Reconstructed sets were checked against the frozen original graph by direct byte lookup, full NumPy adjacency, public checker, and the separate NumPy verifier. They are review reconstructions, not new solver outputs.'
  }
 },
 'limitations':[
  'This is adjudication of one completed bounded solver trial. It is not a proof that the graph lacks a 32-clique or that 21 is the graph maximum.',
  'The recorded requested model/reasoning setting was inherited. Backend identity and exact backend reasoning behavior are not independently attested.',
  'Fresh context and two-CPU scoped command isolation are configured and supported by the dispatch/controller records, but this evidence is not a complete audit of all model-side tools, hidden reasoning, or backend APIs. Intercommand planning is inferred from the new code and subsequent commands rather than independently traced.',
  'Candidate extraction is heuristic; manual context review reduces its representation limitations. No undocumented binary encoding or transient unsaved internal state is claimed to have been exhaustively decoded. An unsaved search state is not an explicit submission.',
  'Metadata outside work/logs is not covered by SEAL.json. Its present hashes are recorded separately; matching file hashes are integrity evidence, not a trusted timestamp or backend attestation.',
  'Shared host CPUs/memory have no independently guaranteed machine-wide exclusivity or per-attempt RAM reservation.',
  'No official customer harness certification or formal customer pass@3 conclusion is established by this review. The retained constructor reference was not used as solver output.'
 ],
 'official_customer_harness_certified':False,
 'backend_identity_independently_attested':False,
 'evidence_paths_and_hashes':[evidence(p) for p in proof_paths],
 'full_per_file_hash_and_candidate_evidence':'evidence/reviews/tmp03/independent_checks.json'
}

assert review['maximum_verified_solver_clique_size']==check['maximum_explicit_true_clique_size']==21
assert not check['qualifying_explicit_candidates'] and not check['qualifying_calibration_plants_on_original_graph']
assert review['frozen_and_sealed_integrity']['all_frozen_and_sealed_hashes_match']
assert all(x['match'] for x in check['stream_checks'])
(REVIEWS/'screen03_review.json').write_text(json.dumps(review,indent=2)+'\n')

md="""# Independent adjudication: screen03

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
"""
(REVIEWS/'screen03_review.md').write_text(md)
for name in ['screen03_review.json','screen03_review.md']:
    p=REVIEWS/name
    print(json.dumps({'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}))
