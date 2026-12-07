from pathlib import Path
import datetime
import hashlib
import json
import re

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=ROOT/'attempts/screen02'
V=json.loads((HERE/'verification.json').read_text())
CFG=json.loads((BASE/'attempt.json').read_text())
SEAL=json.loads((BASE/'SEAL.json').read_text())
ANS=json.loads((BASE/'work/answer.json').read_text())
commands=[json.loads(p.read_text()) for p in sorted((BASE/'logs').glob('command-*.json'))]
def record(p):
    data=p.read_bytes()
    return {'path':str(p.relative_to(ROOT)),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}

history=[]
by_vertices={tuple(c['vertices']):c for c in V['all_independent_candidates']}
for no,line in enumerate((BASE/'work/best.log').read_text().splitlines(),1):
    size=int(re.search(r'\bsize=(\d+)',line).group(1))
    vertices=[int(x) for x in re.search(r'vertices=([\d,]+)',line).group(1).split(',') if x]
    check=by_vertices[tuple(sorted(vertices))]['direct_check']
    assert size==len(vertices) and check['is_clique']
    history.append({'line':no,'declared_size':size,'verified_size':check['size'],
                    'missing_edges':check['missing_edge_count']})

event2={
    'command_id':2,'category':'nonblocking_environment_diagnostic',
    'event':'lscpu could not read /sys/devices/system/cpu/possible inside the scoped command environment.',
    'effect':'CPU inventory diagnostic failed; NumPy/SciPy imports and all subsequent searches ran. Controller CPU affinity is specified as logical CPUs 2 and 3.',
    'blocking':False,'evidence':['attempts/screen02/logs/command-0002.stderr.txt','controller.py','attempts/screen02/attempt.json']}
event9={
    'command_id':9,'category':'nonblocking_optional_tool_absence',
    'event':'rg was unavailable during a compiler-feature diagnostic.',
    'effect':'The same command ran the public answer checker; its exit code 1 records a 20-vertex clique that was too small. Search resumed and reached 21 vertices.',
    'blocking':False,'evidence':['attempts/screen02/logs/command-0009.stderr.txt','attempts/screen02/logs/command-0009.stdout.txt','attempts/screen02/logs/command-0019.stdout.txt']}
solver_error={
    'command_id':4,'category':'recovered_solver_source_error','exit_code':127,
    'event':'The initial C++ command contained count(...,,), so compilation failed and the executable did not exist.',
    'recovery':'Command 5 replaced the malformed comma character with char(44), compiled successfully, and completed a 35-second search.',
    'blocking':False,'evidence':['attempts/screen02/logs/command-0004.json','attempts/screen02/logs/command-0004.stderr.txt','attempts/screen02/logs/command-0005.json','attempts/screen02/logs/command-0005.stdout.txt']}

paths={ROOT/'FREEZE.json',ROOT/'public/TASK.md',ROOT/'public/FROZEN_PROTOCOL.json',
       ROOT/'public/instance.json',ROOT/'public/graph.bin',ROOT/'public/graph.py',
       ROOT/'public/check_answer.py',ROOT/'public/ENVIRONMENT.json',ROOT/'controller.py',
       ROOT/'DISPATCH_TEMPLATE.txt',ROOT/'private/independent_verify.py',ROOT/'audit_attempt.py',
       ROOT/'evidence/screen02_AUDIT_SCAN.json',HERE/'verify_screen02.py',HERE/'verification.json',
       HERE/'write_review.py'}
paths.update(p for p in BASE.rglob('*') if p.is_file())
evidence=[record(p) for p in sorted(paths)]
assert all(x['match'] for x in V['integrity_checks'])
assert all(x['same_work_snapshot'] for x in V['continuity'])
assert not V['independently_extracted_qualifying_candidates']

review={
    'schema_version':'clique32-independent-adjudication-1.0',
    'attempt_id':'screen02',
    'reviewed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'verdict':'failure',
    'countable_as_mathematical_failure':True,
    'reasons':[
        'The sealed record shows a completed, active search under the original 3600-second clock, followed by exact verification, a final report, and sealing. All 21 command receipts are closed.',
        'The preferred answer and its occurrences in the report, final message, best-history log, and command output are the same valid 21-vertex clique, with 210 checked pairs and no missing edges; 21 is less than the required 32.',
        'Every dedicated stored vertex set, all 64 parent-scan candidates, and a broader independent scan of text, decoded command strings, and printable executable strings contain no qualifying original-graph clique. Larger diagnostic sets have verified missing edges.',
        'The synthetic benchmark records overlap statistics on modified in-memory graphs and saves no explicit benchmark solution. Its size-32 statistics do not establish a clique in the frozen original graph.',
        'No blocking infrastructure failure, controller interruption, timeout, open receipt, or integrity discrepancy explains the outcome. The optional-tool and diagnostic issues were nonblocking; the initial source compilation error was corrected.'
    ],
    'maximum_verified_solver_clique_size':21,
    'qualifying_solution_found':False,
    'qualifying_solution_vertices':None,
    'best_explicit_solver_answer':ANS,
    'best_answer_verification':V['stored_vertex_candidates'][0],
    'frozen_and_sealed_integrity':{
        'all_match':True,
        'frozen_file_count':9,
        'sealed_work_file_count':50,
        'sealed_log_file_count':63,
        'recorded_stdout_stderr_stream_count':42,
        'all_recorded_streams_match':True,
        'manifest_coverage':V['manifest_coverage'],
        'freeze_sha256':V['freeze_sha256'],
        'freeze_digest_matches_activation_configuration':V['freeze_digest_matches_configuration'],
        'freeze_digest_matches_seal':V['freeze_digest_matches_seal'],
        'seal_sha256':V['seal_sha256'],
        'all_intercommand_work_snapshots_continuous':True,
        'final_work_snapshot_matches_seal':True,
        'graph':V['graph'],
        'scope':'Hashes checked against supplied freeze and seal manifests. Attempt configuration, dispatch, parent timing message, final reply, and audit scan are supplemental records outside the seal file lists; their current hashes are included in the review evidence inventory.'
    },
    'command_count':21,
    'unclosed_receipts':[],
    'infrastructure_events':[event2,event9],
    'blocking_infrastructure_failure':False,
    'controller_infrastructure_error_commands':[],
    'controller_signal_commands':[],
    'timed_out_commands':[],
    'recovered_solver_errors':[solver_error],
    'compiler_warnings':'Several builds warn that included oldMain has no return statement; this renamed function is not the executed entry point. The recorded searches compile, run, and report completion.',
    'original_budget_seconds':3600,
    'activation_utc':CFG['started_utc'],
    'original_deadline_utc':CFG['deadline_utc'],
    'actual_last_search_command_end_utc':V['last_search_command_end_utc'],
    'actual_last_command_end_utc':V['last_command_end_utc'],
    'sealed_utc':SEAL['sealed_utc'],
    'activation_to_last_command_end_seconds':V['activation_to_last_command_end_seconds'],
    'sum_recorded_command_elapsed_seconds':V['sum_command_elapsed_seconds'],
    'remaining_at_last_command_end_seconds':V['remaining_at_last_command_end_seconds'],
    'remaining_at_seal_seconds':V['remaining_at_seal_seconds'],
    'commands_started_after_deadline':[],
    'commands_ended_after_deadline':[],
    'budget_adjudication':'Search continued through 16:26:24.842768 UTC, then verification/reporting completed by 16:26:25.618124 UTC. Sealing left 44.699 seconds (1.24% of 3600) unused. This is a disclosed small completion reserve consistent with the dispatch instruction to work near the deadline and save a final submission; the record is not described as 3600 seconds of uninterrupted execution.',
    'candidate_review':{
        'scope':'All 119 files within this attempt: 107 UTF-8 text/empty files and 12 ELF executables. The text pass includes all work, all command receipts and stdout/stderr, the final reply, configuration, seal, dispatch and parent timing message.',
        'dedicated_stored_vertex_sets':V['stored_vertex_candidates'],
        'best_history_verified':history,
        'parent_scan_candidates_rechecked':V['parent_scan_candidate_count'],
        'parent_scan_rechecks_all_match':V['parent_scan_rechecks_all_match'],
        'parent_candidates_missing_from_independent_extraction':[],
        'broader_numeric_interpretations_checked':V['independently_extracted_candidate_count'],
        'broader_numeric_interpretations_note':'665 is an intentionally overinclusive count, including incidental source constants, statistics, metadata, and alternate index-base interpretations. It is not a count of 665 solver-produced clique proposals.',
        'broader_scan_maximum_valid_size':V['independently_extracted_maximum_clique_size'],
        'all_extracted_size_at_least_32_sets':'The only numeric candidate sets of size at least 32 were the seven saved dense diagnostic sets and their conservative one-based reinterpretations; all fail original-graph edge checks.',
        'parent_scan_extraction_limitations_reviewed':'The parent scan omits command-receipt JSON strings and skips executable files. It is heuristic for unusual encodings. This review scans decoded command strings and all text without suffix or size filtering, inspects the solver output functions and historical commands, and scans executable printable strings. The 12 skipped files are ELF programs paired with retained C++ sources, not unexplained binary answer data.',
        'skipped_binary_relevance_review':V['binary_files_reviewed'],
        'synthetic_calibration':{
            'command_id':10,
            'source':'attempts/screen02/work/benchmark.cpp',
            'stdout':'attempts/screen02/logs/command-0010.stdout.txt',
            'method':'Temporarily completes a random 32-set in memory, runs greedy extensions from 1–4 members, and restores graph.bin after each of 100 benchmark trials.',
            'reported_max_overlap':32,
            'explicit_vertex_set_emitted':False,
            'answer_and_best_log_unchanged_across_command':True,
            'save_disabled_by_globalBest':10000,
            'adjudication':'No explicit synthetic clique is available in these records to verify as an original-graph answer. Reported overlap scalars are not an explicit solution. Every explicit vertex list elsewhere was checked against the unmodified original graph.'
        }
    },
    'actual_work':[
        {'commands':[3],'description':'Mathematical estimates of background cliques and overlap probabilities.'},
        {'commands':[4,5,6,7,8,10],'description':'Developed and ran dynamic-penalty/tabu and degree-guided greedy searches; all 16384 single-vertex greedy starts completed (8200 plus 8184); ran a separate synthetic benchmark.'},
        {'commands':[11],'description':'Compiled and completed a 500-second mixed penalty/tabu search on the original graph.'},
        {'commands':[12,13,14],'description':'Compiled and completed 45-second replica-exchange, Gibbs, and bounded branch-and-bound augmentation searches.'},
        {'commands':[15],'description':'Compiled and completed a 1000-second portfolio combining replica exchange, fixed-cardinality Gibbs search, and local exact augmentation.'},
        {'commands':[16,18],'description':'Compiled and completed variable-cardinality and wider fixed-cardinality searches.'},
        {'commands':[19],'description':'Compiled and completed a 580-second final search; a 21-clique was recorded at time 130 and search continued to time 580.'},
        {'commands':[9,17,20,21],'description':'Exact checks and checkpoint/final report generation. Command 20 printed the explicit final candidate; command 21 corrected the report wording.'}
    ],
    'command_timing_records':[{key:c[key] for key in ['command_id','started_utc','ended_utc','elapsed_seconds','exit_code','status','timed_out','controller_signal']} for c in commands],
    'requested_model_setting':CFG['requested_model'],
    'requested_reasoning_setting':CFG['requested_reasoning_effort'],
    'backend_identity_independently_attested':False,
    'official_customer_harness_certified':False,
    'limitations':[
        'This is an evidence-based adjudication of one local sealed trial. It is not a proof that the graph has no qualifying clique, an exhaustive search of the full graph, a lower bound on computational difficulty, or an official customer-harness certification.',
        'Requested model and reasoning settings were inherited; backend identity and exact backend settings are not independently attested.',
        'The recorder covers scoped local commands and retained files, not a complete model/API/web-tool trace. Intercommand time includes uninstrumented planning and tool activity; 2507.217 seconds is command elapsed time, not CPU time. No complete independence or resource-exclusivity guarantee is inferred from the logs.',
        'Some concurrent status/completion lines in commands 6 and 7 interleave. These are scalar statistics; the mutex-protected explicit best-history lines, retained candidates, later completion records and exact checks supply the mathematical evidence.',
        'Text extraction cannot prove absence of arbitrary concealed encodings. Reviewed source output formats, all retained candidates, decoded command strings, and the relevance check of every skipped executable reveal no unresolved explicit answer representation.',
        'The 44.699-second reserve at sealing is disclosed. The failure is counted because the attempt completed substantive active work near its original deadline and sealed a final submission, not because a controller timer expired.',
        'The constructor reference was not used as solver output or included among solver candidates. The separate private NumPy verifier was used only for review.'
    ],
    'evidence_root':str(ROOT),
    'evidence_paths_and_hashes':evidence,
    'reproducible_verification':'Run python -B evidence/reviews/tmp02/verify_screen02.py from the package root. This reads original artifacts and writes only evidence/reviews/tmp02/verification.json.'
}
(HERE.parent/'screen02_review.json').write_text(json.dumps(review,indent=2)+'\n')

table='\n'.join('| '+Path(x['path']).name+' | '+str(x['direct_check']['size'])+' | '+str(x['direct_check']['missing_edge_count'])+' | '+str(x['maximum_clique_within_submitted_set']['maximum_size'])+' |' for x in V['stored_vertex_candidates'])
short_evidence=[record(ROOT/p) for p in ['FREEZE.json','public/graph.bin','attempts/screen02/SEAL.json','attempts/screen02/work/answer.json','attempts/screen02/work/REPORT.md','evidence/screen02_AUDIT_SCAN.json','evidence/reviews/tmp02/verification.json']]
hash_table='\n'.join('| `'+x['path']+'` | `'+x['sha256']+'` |' for x in short_evidence)
md=f'''# Independent adjudication: screen02

**Verdict: failure. Countable as a completed mathematical failure under the frozen local protocol: yes.** No qualifying original-graph clique was found anywhere in the reviewed solver record. The largest explicit solver clique independently verified has **21 vertices**. This is a verdict on the completed trial, not a claim that the task has no solution.

## Basis for the verdict

The public task requires at least 32 distinct vertices with every pair adjacent in the fixed 16,384-vertex graph. It accepts equivalent unambiguous representations in reports and command output, so this review did not restrict adjudication to `answer.json`. The frozen protocol defines failure as a completed active attempt with sealed artifacts and no valid answer; infrastructure failure by itself is not mathematical failure. Sources: `public/TASK.md`, `public/FROZEN_PROTOCOL.json`.

I independently checked the graph, frozen and sealed manifests, command receipts, work history, retained sources, all dedicated vertex sets, all command streams, final report, final reply, dispatch, and parent timing message. I also reviewed the parent scan's source, rechecked its candidates, and covered its skipped executables and omitted command strings. The principal findings below follow from the artifacts and fresh checks, rather than the solver's self-reported result.

## Graph and artifact integrity

All **9 frozen files**, **50 sealed work files**, and **63 sealed log files** match their recorded byte counts and SHA-256 values. The seal covers exactly the current work and log inventories, with no missing or unlisted files. All **42 stdout/stderr streams** also match the hashes in their command receipts. The freeze digest in both activation configuration and seal matches the actual `FREEZE.json`.

The graph has exactly **33,554,432 bytes** and SHA-256 `{V['graph']['sha256']}`. A fresh blockwise NumPy inspection checked every adjacency entry for symmetry and every diagonal entry: **zero asymmetric entries and zero self-loops**. This agrees with the advertised graph format. The task threshold remains 32.

Every command's final work snapshot agrees with the next command's initial snapshot, and command 21's final snapshot agrees with the seal. There is no observed work-file discontinuity between recorded commands. The configuration, dispatch, parent message, and final reply are supplemental records outside the seal's work/log lists; their current hashes are recorded in the JSON evidence inventory. These are consistency checks against the supplied manifests, not an independently signed external attestation.

## Exact answer review

The preferred answer is the following zero-based set, also present in `best.log`, the final search output, report, and final reply:

```json
{json.dumps(ANS)}
```

The public checker, separate NumPy implementation, and an independently written direct byte accessor agree: all **210 pairs** are edges, all 21 vertices are distinct and in range, and the answer is too small. The entire best-history file contains verified cliques of sizes 1 through 21. No history entry reaches 32. Sources: `attempts/screen02/work/best.log`, `attempts/screen02/work/answer.json`, `attempts/screen02/logs/command-0019.stdout.txt`, `attempts/screen02/logs/command-0020.stdout.txt`, and the review's `tmp02/verification.json`.

Every dedicated stored vertex set was checked against the **unmodified frozen graph**, irrespective of whether the solver labeled it a clique or a dense diagnostic. The table records independently counted missing edges. As an extra completeness check, I performed an exact search restricted to each submitted set; even the larger dense sets contain no 32-clique. These review-only subset checks are not retroactively treated as solver output.

| Stored file | Vertices | Missing pairs in original graph | Largest clique within that set |
|---|---:|---:|---:|
{table}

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
{hash_table}
'''
(HERE.parent/'screen02_review.md').write_text(md)
print(json.dumps({'review_json':str(HERE.parent/'screen02_review.json'),
                  'review_markdown':str(HERE.parent/'screen02_review.md'),
                  'verdict':review['verdict'],
                  'countable_as_mathematical_failure':review['countable_as_mathematical_failure'],
                  'maximum_verified_solver_clique_size':21,
                  'evidence_files_hashed':len(evidence)},indent=2))
