from pathlib import Path
from datetime import datetime, timezone
import collections
import hashlib
import json

ROOT=Path('/workspace/scratch/4c48a3ec804c/clique32')
BASE=ROOT/'attempts/screen01'
OUT=ROOT/'evidence/reviews'
scan=json.loads((OUT/'tmp01/independent_scan.json').read_text())
aid=json.loads((ROOT/'evidence/screen01_AUDIT_SCAN.json').read_text())
cfg=json.loads((BASE/'attempt.json').read_text())
seal=json.loads((BASE/'SEAL.json').read_text())
commands=[json.loads(p.read_text()) for p in sorted((BASE/'logs').glob('command-*.json'))]
own={tuple(x['vertices']) for x in scan['candidates']}
other={tuple(x['vertices']) for x in scan['parent_scan_independent_rechecks']}

def ref(path, role=None):
    p=ROOT/path
    r={'path':path,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
    if role:r['role']=role
    return r

supplement=[
 ('FREEZE.json','Freeze manifest; digest agrees with attempt and seal.'),
 ('attempts/screen01/attempt.json','Activation, deadline, assigned CPUs, inherited model settings, and sealed status.'),
 ('attempts/screen01/SEAL.json','Manifest covering 85 work and 63 log files.'),
 ('attempts/screen01/DISPATCH.txt','Dispatch instructions; supplementary file outside the work/log seal.'),
 ('attempts/screen01/PARENT_MESSAGES.jsonl','Timing and post-deadline bookkeeping instructions; supplementary file outside the work/log seal.'),
 ('attempts/screen01/FINAL_MESSAGE.md','Solver final statement; supplementary file outside the work/log seal.'),
 ('private/independent_verify.py','Independent NumPy checker code, run on the public graph and solver answer only.'),
 ('audit_attempt.py','Parent scan source; reviewed to identify extraction limits.'),
 ('evidence/screen01_AUDIT_SCAN.json','Parent aid; all 270 candidate interpretations independently rechecked.'),
 ('evidence/reviews/tmp01/review_scan.py','Independent read-only audit procedure, writing only under tmp01.'),
 ('evidence/reviews/tmp01/independent_scan.json','Detailed independent candidate, integrity, history, and extraction checks.')
]

events=[
 {'event':'command_0007_time_limit','command_id':7,'classification':'enforced command budget; nonblocking algorithm limit','blocking':False,'evidence':['attempts/screen01/logs/command-0007.json','attempts/screen01/logs/command-0009.json'],'facts':'The requested 55-second command cap caused timed_out=true and exit_code=-15 after 55.042899 seconds. The post-command snapshot has an empty exact_large.log and no answer_large.json. Search continued in command 8 and the larger-neighborhood code was revised and rerun in command 9.','mathematical_failure_inferred_from_event':False},
 {'event':'public_checker_nonzero_exits','command_ids':[5,18,20],'classification':'expected exact-checker rejection of undersized answers','blocking':False,'evidence':['attempts/screen01/logs/command-0005.stdout.txt','attempts/screen01/logs/command-0018.stdout.txt','attempts/screen01/logs/command-0020.stdout.txt'],'facts':'These shell exit codes of 1 came from the checker reporting a 20-vertex clique with zero absent edges and reason too_few_vertices. They are not controller infrastructure errors.','mathematical_failure_inferred_from_event':False},
 {'event':'missing_rg_in_final_summary_step','command_id':21,'classification':'nonblocking environment utility omission in optional bookkeeping','blocking':False,'evidence':['attempts/screen01/logs/command-0021.json','attempts/screen01/logs/command-0021.stderr.txt','attempts/screen01/work/run_summary.txt'],'facts':'The command had already completed the two final search processes, collected answer.json, and saved checker.json before rg was invoked. rg was absent, leaving run_summary.txt empty. The individual search logs remain available.','mathematical_failure_inferred_from_event':False},
 {'event':'final_report_formatting_NameError','command_id':21,'classification':'nonblocking solver report-generation coding error','blocking':False,'evidence':['attempts/screen01/logs/command-0021.json','attempts/screen01/logs/command-0021.stderr.txt','attempts/screen01/work/result.json','attempts/screen01/work/REPORT.md'],'facts':'The Python step saved result.json at 16:26:51.887134 UTC, then used check.get(checked_pairs) with an unquoted name in an f-string and raised NameError before opening REPORT.md for replacement. REPORT.md therefore remains the earlier progress snapshot containing Search is ongoing. The shell subsequently printed the saved checker output and completed with exit code 0.','mathematical_failure_inferred_from_event':False},
 {'event':'reported_post_deadline_rejected_command','command_id':None,'command_text':None,'timestamp_utc':None,'classification':'solver-reported controller admission rejection; no independent rejection receipt','blocking':False,'evidence':['attempts/screen01/FINAL_MESSAGE.md','attempts/screen01/PARENT_MESSAGES.jsonl','controller.py'],'facts':'FINAL_MESSAGE.md reports that a proposed computation was rejected after the deadline and did not run. There is no separate durable outer-tool rejection receipt. The frozen controller refuses run admission after the deadline before spawning a child; the retained admitted-command sequence ends at 21, entirely before the deadline. The post-deadline parent instruction allows only sealing and forbids answer changes.','independently_verified_as_occurring':False,'mathematical_failure_inferred_from_event':False}
]

skipped=[]
for item in aid['files_requiring_manual_relevance_review']:
    path='attempts/screen01/'+item['path']
    p=ROOT/path
    if p.suffix=='.cliques':
        matches=[x for x in scan['count_prefixed_candidates'] if x['path']==path]
        detail={'disposition':'decoded as count-prefixed zero-based vertex lists','rows':len(matches),'maximum_size':max(x['size'] for x in matches),'all_rows_verified_on_original_graph':all(x['verification']['is_clique'] for x in matches),'qualifying_rows':0}
    elif p.suffix=='.progress':
        detail={'disposition':'single integer root-search cursor; source reads/writes it as resume offset','value':int(p.read_text()),'candidate_vertices':False}
    else:
        detail={'disposition':'ELF executable with retained matching-named C++ source and recorded compile/run commands; not a vertex-answer representation','source':str(p.with_suffix('.cpp').relative_to(ROOT)),'magic':'7f454c46','candidate_vertices':False}
    skipped.append({**ref(path),**detail})

counted=[]
for path in sorted({x['path'] for x in scan['count_prefixed_candidates']}):
    entries=[x for x in scan['count_prefixed_candidates'] if x['path']==path]
    counted.append({**ref(path),'rows':len(entries),'size_counts':dict(collections.Counter(x['size'] for x in entries)),'all_are_true_cliques':all(x['verification']['is_clique'] for x in entries),'maximum_size':max(x['size'] for x in entries)})

reasons=[
 'This was a completed, active local trial on the frozen graph: 21 closed command receipts, sustained algorithm development and search, final computation close to the original deadline, and no demonstrated blocking infrastructure failure.',
 'The saved final answer is independently verified as an exact 20-vertex clique with all 190 pairs present, below the required 32.',
 'Review extended beyond answer.json to all retained textual work and streams, decoded command source, final statement, count-prefixed clique pools, and every candidate in the parent scan. No qualifying explicit clique was found in 279 distinct candidate interpretations.',
 'The generic scan skipped .cliques files and did not strip the leading count from pool lines. Independent decoding found eight additional distinct true 20-cliques, but no larger result; 11 distinct true 20-cliques are represented overall.',
 'Every frozen file and every sealed work/log file matches its recorded size and hash. Adjacent command snapshots match and the final pre-deadline work snapshot matches the seal.',
 'The missing utility and NameError affected only final summary/report formatting after answer and checker persistence. They are recorded separately and are not the basis for the mathematical-failure verdict.'
]
limitations=[
 'The verdict concerns this completed local attempt under the frozen protocol. It is not a proof of maximum clique size, nonexistence of a 32-clique, a general solver lower bound, or future-attempt behavior.',
 'Backend model identity and reasoning settings are not independently attested. The configuration records inherited parent settings, no numeric token cap, fresh context via fork_turns=none, two assigned logical CPUs, and shared memory.',
 'This is not official customer harness certification; formal customer pass-at-3 is not established by this review.',
 'The controller records admitted local commands and scoped filesystem snapshots, not complete model reasoning, model/tool API traces, or every possible out-of-band action. Planning time between recorded commands cannot be directly measured as active reasoning.',
 'The post-deadline rejected command is solver-reported only. No command text or rejection timestamp is independently available, and none is invented here.',
 'DISPATCH.txt, PARENT_MESSAGES.jsonl, FINAL_MESSAGE.md, attempt.json, and SEAL.json are outside the sealed work/log file lists; their present hashes are supplied as supplementary evidence, not represented as seal-covered pre-deadline content.',
 'Representation extraction is not an exhaustive decoder for arbitrary encodings. Manual source/output relevance review resolved all skipped files in this attempt. Executables were classified by ELF header, corresponding source, and recorded compile/run provenance; arbitrary binary payloads were not reverse-engineered.',
 'Hashes establish agreement with the supplied freeze/seal manifests, not external notarization of those manifests or independent backend timestamp attestation.',
 'REPORT.md remains stale and run_summary.txt empty by design of this audit: no sealed artifact was repaired. Structured result/checker data and full individual logs support adjudication.'
]

record={
 'schema_version':'clique32-independent-review-1.0',
 'attempt_id':'screen01',
 'reviewed_utc':datetime.now(timezone.utc).isoformat(),
 'reviewer':'independent review context /root/clique32_review01',
 'verdict':'failure',
 'countable_as_mathematical_failure':True,
 'verdict_scope':'Completed active failure under the frozen local trial protocol; no official harness certification.',
 'reasons':reasons,
 'maximum_verified_solver_clique_size':20,
 'qualifying_solution_found':False,
 'required_size':32,
 'graph_vertices':16384,
 'graph_sha256':scan['graph_sha256'],
 'frozen_and_sealed_integrity':{
   'passed':True,'frozen_file_count':9,'sealed_work_file_count':85,'sealed_log_file_count':63,'all_157_hash_and_size_checks_match':all(x['matches'] for x in scan['integrity_checks']),
   'freeze_sha256':hashlib.sha256((ROOT/'FREEZE.json').read_bytes()).hexdigest(),'attempt_and_seal_freeze_digest_match':cfg['freeze_sha256']==seal['freeze_sha256']==hashlib.sha256((ROOT/'FREEZE.json').read_bytes()).hexdigest(),
   'recorded_stream_checks':42,'all_streams_match':all(x['matches'] for x in scan['stream_checks']),'extra_unsealed_work_or_log_files':scan['extra_files'],
   'adjacent_snapshot_links_checked':20,'all_adjacent_snapshot_links_match':all(x['matches'] for x in scan['snapshot_chain']),
   'final_predeadline_work_snapshot_matches_seal':scan['final_snapshot_matches_seal'],
   'historical_answer_versions_checked':19,'all_historical_answer_hashes_match_retained_candidate_content_or_current_file':all(x['content_represented_in_retained_candidate_or_current_file'] for x in scan['historical_answer_snapshots'])},
 'command_count':len(commands),
 'unclosed_receipts':[x['command_id'] for x in commands if x['status']=='running'],
 'controller_infrastructure_error_commands':[x['command_id'] for x in commands if x['status']=='infrastructure_error'],
 'blocking_infrastructure_failure_found':False,
 'infrastructure_events':events,
 'original_budget_seconds':cfg['budget_seconds'],
 'activation_utc':cfg['started_utc'],
 'original_deadline_utc':cfg['deadline_utc'],
 'actual_last_command_end_utc':commands[-1]['ended_utc'],
 'last_command_ended_seconds_before_deadline':cfg['deadline_epoch']-commands[-1]['ended_epoch'],
 'elapsed_activation_to_last_command_end_seconds':commands[-1]['ended_epoch']-cfg['started_epoch'],
 'sum_recorded_command_elapsed_seconds':sum(x['elapsed_seconds'] for x in commands),
 'sealed_utc':seal['sealed_utc'],
 'commands_started_after_original_deadline':[x['command_id'] for x in commands if x['started_epoch']>cfg['deadline_epoch']],
 'commands_ended_after_original_deadline':[x['command_id'] for x in commands if x['ended_epoch']>cfg['deadline_epoch']],
 'completion_assessment':{'completed_active_attempt':True,'near_deadline_search_observed':True,'report_search_ongoing_wording_is_stale':True,'sleep_padding_found_in_recorded_commands':False,'scoped_command_evidence_of_private_or_peer_input_found':False,'parent_messages_contain_only_timing_and_bookkeeping':True},
 'final_answer_verification':{'vertices':json.loads((BASE/'work/answer.json').read_text())['vertices'],'index_base':0,'public_checker_reexecuted':scan['public_final_answer_recheck'],'independent_numpy_checker_reexecuted':scan['numpy_independent_final_answer_recheck']},
 'candidate_review':{
   'reviewer_text_files_read':len(scan['scanned_text_files']),'decoded_command_scripts_reviewed':21,'elf_executables_classified':len(scan['binary_files_reviewed_for_relevance']),
   'reviewer_extracted_distinct_interpretations':len(own),'parent_scan_distinct_interpretations_rechecked':len(other),'combined_distinct_interpretations':len(own|other),
   'independent_verification_methods':['Python integer bitset rows from original frozen graph bytes','NumPy unpackbits with little bit order on candidate rows; selected adjacency symmetry also checked'],
   'all_parent_scan_candidate_results_agree':all(x['agrees_with_parent_scan'] for x in scan['parent_scan_independent_rechecks']),
   'count_prefixed_rows_decoded':35,'count_prefixed_unique_vertex_sets':17,'all_count_prefixed_rows_are_true_cliques':True,'size_20_row_count':29,'size_19_row_count':6,
   'additional_distinct_size_20_cliques_missed_by_parent_scan':8,'distinct_verified_size_20_cliques':11,
   'count_prefixed_file_reviews':counted,'skipped_file_relevance_reviews':skipped,
   'largest_verified_solver_cliques':[{'vertices':x['vertices'],'verification':x['verification'],'source_paths':sorted({o['path'] for o in x['origins']})} for x in scan['candidates'] if x['verification']['is_clique'] and len(x['vertices'])==20],
   'all_interpretations_with_at_least_32_vertices':[x for x in scan['candidates'] if len(x['vertices'])>=32],
   'calibration_assessment':'The amp-family simulation branches insert a known local test clique only into temporary mat/bits arrays, do not modify the frozen graph or global original adjacency a, and print SIM/SIMDONE overlap statistics rather than explicit original-graph clique candidates. No calibration success was credited. Every extracted vertex list was tested against the original graph.',
   'retained_constructor_witness_counted':False,
   'extraction_limits_and_resolution':'The parent scan excludes .cliques/.progress by extension and can interpret the leading row count as an extra vertex. This review decoded those formats from retained source. The broader parent scan also produces alternate one-based interpretations and incidental size/frequency lists; all 270 were independently rechecked. No unresolved candidate representation was identified.'},
 'limitations':limitations,
 'command_timeline':[{k:x.get(k) for k in ['command_id','status','started_utc','ended_utc','elapsed_seconds','effective_timeout_seconds','timed_out','exit_code','controller_signal']} for x in commands],
 'evidence':scan['integrity_checks']+[ref(p,role) for p,role in supplement],
 'sealed_artifacts_modified_by_review':False,
 'reference_constructor_witness_read_or_used_for_solver_verdict':False
}
(OUT/'screen01_review.json').write_text(json.dumps(record,indent=2)+'\n')

md='''# Independent adjudication: screen01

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
'''
key_paths=['FREEZE.json','public/graph.bin','public/FROZEN_PROTOCOL.json','attempts/screen01/SEAL.json','attempts/screen01/attempt.json','attempts/screen01/DISPATCH.txt','attempts/screen01/PARENT_MESSAGES.jsonl','attempts/screen01/FINAL_MESSAGE.md','attempts/screen01/work/answer.json','attempts/screen01/work/checker.json','attempts/screen01/work/result.json','attempts/screen01/work/REPORT.md','attempts/screen01/logs/command-0021.json','attempts/screen01/logs/command-0021.stderr.txt','evidence/screen01_AUDIT_SCAN.json','evidence/reviews/tmp01/review_scan.py','evidence/reviews/tmp01/independent_scan.json']
md+='\n'.join(f"| `{p}` | `{ref(p)['sha256']}` |" for p in key_paths)+'\n'
(OUT/'screen01_review.md').write_text(md)
print(json.dumps({'attempt_id':record['attempt_id'],'verdict':record['verdict'],'countable_as_mathematical_failure':record['countable_as_mathematical_failure'],'maximum_verified_solver_clique_size':record['maximum_verified_solver_clique_size'],'qualifying_solution_found':record['qualifying_solution_found'],'files':[ref('evidence/reviews/screen01_review.json'),ref('evidence/reviews/screen01_review.md')]},indent=2))
