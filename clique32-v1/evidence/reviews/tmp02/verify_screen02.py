"""Read-only adjudication helper; writes only beside this file.

This is independently written for this review. It checks the parent scan as
an additional input, not as the source of its candidate extraction or verdict.
"""
from pathlib import Path
import ast
import collections
import hashlib
import importlib.util
import json
import re
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
BASE = ROOT / 'attempts/screen02'

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def readj(p):
    return json.loads(p.read_text())

def file_record(p):
    return {'path': str(p.relative_to(ROOT)), 'bytes': p.stat().st_size,
            'sha256': digest(p)}

freeze = readj(ROOT / 'FREEZE.json')
seal = readj(BASE / 'SEAL.json')
cfg = readj(BASE / 'attempt.json')
integrity = []
for item in freeze['files']:
    p = ROOT / item['path']
    actual = file_record(p)
    integrity.append({'kind': 'freeze', **actual, 'match':
                      actual['bytes'] == item['bytes'] and actual['sha256'] == item['sha256']})
coverage = {}
for section, folder in [('work_files','work'),('log_files','logs')]:
    listed = {x['path'] for x in seal[section]}
    actual_paths = {str(p.relative_to(BASE/folder)) for p in (BASE/folder).rglob('*') if p.is_file()}
    coverage[folder] = {'listed_count':len(listed), 'actual_count':len(actual_paths),
                        'unlisted': sorted(actual_paths-listed), 'missing':sorted(listed-actual_paths)}
    for item in seal[section]:
        p = BASE / folder / item['path']
        actual = file_record(p)
        integrity.append({'kind':section, **actual, 'match':
                          actual['bytes'] == item['bytes'] and actual['sha256'] == item['sha256']})
commands = [readj(p) for p in sorted((BASE/'logs').glob('command-*.json'))]
stream_checks = []
for c in commands:
    for name in ['stdout','stderr']:
        ref = c[name]
        p = BASE/'logs'/ref['path']
        stream_checks.append({'command':c['command_id'],'stream':name,'match':
                              p.stat().st_size == ref['bytes'] and digest(p) == ref['sha256']})
continuity = []
for a,b in zip(commands,commands[1:]):
    continuity.append({'from':a['command_id'],'to':b['command_id'],
                       'same_work_snapshot':a['work_after'] == b['work_before'],
                       'gap_seconds':b['started_epoch']-a['ended_epoch']})

# Direct graph byte accessor. The NumPy verifier below is a second edge reader.
meta = readj(ROOT/'public/instance.json')
raw = (ROOT/'public/graph.bin').read_bytes()
n, stride, k = meta['n'],meta['row_bytes'],meta['k']
assert len(raw) == n*stride
assert hashlib.sha256(raw).hexdigest() == meta['graph_sha256']
def edge(u,v):
    return (raw[u*stride+(v>>3)] >> (v&7)) & 1
def test(values):
    distinct = len(values) == len(set(values))
    in_range = all(type(v) is int and 0<=v<n for v in values)
    if not distinct or not in_range:
        return {'valid_vertices':False,'size':len(values),'success':False}
    missing = [(u,v) for i,u in enumerate(values) for v in values[i+1:] if not edge(u,v)]
    return {'valid_vertices':True,'size':len(values),'checked_pairs':len(values)*(len(values)-1)//2,
            'missing_edge_count':len(missing),'first_missing_edges':missing[:5],
            'is_clique':not missing,'success':len(values)>=k and not missing}

def load_module(name,path):
    spec = importlib.util.spec_from_file_location(name,path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
public = load_module('public_checker',ROOT/'public/check_answer.py')
numpy_verifier = load_module('numpy_verifier',ROOT/'private/independent_verify.py')

# All rows checked for the advertised simple undirected structure, in small
# blocks so the check does not reserve a full unpacked graph per reviewer.
import numpy as np
packed = np.frombuffer(raw,dtype=np.uint8).reshape(n,stride)
diag_count = 0
asymmetric_entries = 0
for start in range(0,n,256):
    stop=min(start+256,n)
    block = np.unpackbits(packed[start:stop],axis=1,bitorder='little')
    columns = np.unpackbits(packed[:,start//8:stop//8],axis=1,bitorder='little')
    asymmetric_entries += int(np.count_nonzero(block != columns.T))
    diag_count += int(block[np.arange(stop-start),np.arange(start,stop)].sum())

candidates = {}
def add(values,origin,base_hint=None,kind='broad_numeric_literal'):
    if not isinstance(values,(tuple,list)) or not 1<=len(values)<=n:
        return
    if any(type(v) is not int for v in values):
        return
    if len(set(values)) != len(values):
        return
    for index_base in ([base_hint] if base_hint in (0,1) else [0,1]):
        normalized=tuple(sorted(v-index_base for v in values))
        if any(v<0 or v>=n for v in normalized):
            continue
        record=candidates.setdefault(normalized,{'vertices':list(normalized),'origins':[]})
        item={'origin':origin,'index_base_interpretation':index_base,'kind':kind}
        if item not in record['origins']:
            record['origins'].append(item)

def scan_text(text,origin):
    # Multiline arrays and tuples, including source initializer braces. Numeric
    # runs between arbitrary delimiters are checked even without candidate labels.
    for m in re.finditer(r'(?<![A-Za-z0-9_])(?:[+]?\d+\s*[,;\s]\s*)+[+]?\d+[,;]?',text):
        values=[int(x) for x in re.findall(r'\d+',m.group())]
        if len(values)>=2:
            add(values,f'{origin}:offset{m.start()}',kind='contiguous_numeric_run')
    for m in re.finditer(r'\[[^\[\]]*\]|\([^()]*\)|\{[^{}]*\}',text):
        frag=m.group()
        if len(frag)>250000:
            continue
        try: value=ast.literal_eval(frag)
        except (ValueError,SyntaxError,TypeError,RecursionError): continue
        add(value,f'{origin}:offset{m.start()}')
    # Exact formats used by the solver's save() routine.
    for lineno,line in enumerate(text.splitlines(),1):
        for pattern in [r'\bvertices\s*=\s*([\d, \t]+)',r'^BEST\s+\d+[^:]*:\s*([\d, \t]+)']:
            for m in re.finditer(pattern,line):
                add([int(x) for x in re.findall(r'\d+',m.group(1))],
                    f'{origin}:line{lineno}',base_hint=0,kind='solver_explicit_output')

def walk_json(obj,origin):
    if isinstance(obj,dict):
        if 'vertices' in obj:
            add(obj['vertices'],origin+'.vertices',obj.get('index_base',0),'explicit_vertices_field')
        for key,value in obj.items():
            walk_json(value,origin+'.'+key)
    elif isinstance(obj,list):
        add(obj,origin)
        for i,v in enumerate(obj):
            if isinstance(v,(dict,list,str)):
                walk_json(v,f'{origin}[{i}]')
    elif isinstance(obj,str):
        scan_text(obj,origin)

text_files=[]
binary_review=[]
for p in sorted(BASE.rglob('*')):
    if not p.is_file(): continue
    data=p.read_bytes()
    rel=str(p.relative_to(ROOT))
    if data.startswith(b'\x7fELF'):
        texts=[s.decode('ascii') for s in re.findall(rb'[\x20-\x7e]{4,}',data)]
        source=p.with_suffix('.cpp')
        binary_review.append({**file_record(p),'type':'ELF executable',
                              'corresponding_source':str(source.relative_to(ROOT)),
                              'source_exists':source.exists(),
                              'printable_string_count':len(texts)})
        scan_text('\n'.join(texts),rel+'::printable_strings')
        continue
    text=data.decode('utf-8')
    text_files.append(file_record(p))
    scan_text(text,rel)
    try: obj=json.loads(text)
    except ValueError: continue
    walk_json(obj,rel)

# Check all independently extracted candidates, including both interpretations
# where the raw representation did not provide a base.
for record in candidates.values():
    record['direct_check']=test(record['vertices'])

# The parent's 64 extracted candidates are rechecked independently and then
# compared to this wider pass. This is supplementary coverage, not a verdict.
scan_path=ROOT/'evidence/screen02_AUDIT_SCAN.json'
parent_scan=readj(scan_path)
parent_checks=[]
for entry in parent_scan['candidates']:
    values=entry['vertices']
    result=test(values)
    np_result=numpy_verifier.verify(values,ROOT/'public')
    parent_checks.append({'vertices':values,'direct_check':result,'numpy_check':np_result,
                          'parent_claim_matches':result['success']==entry['public']['success'] and
                          result['missing_edge_count']==entry['public']['missing_edge_count'],
                          'found_by_independent_extractor':tuple(values) in candidates})

# Enumerate all dedicated stored vertex candidates with all three readers.
# Exact maximum clique inside each diagnostic set is a review-only completeness
# check; any subsets it finds are not retroactively called solver output.
def max_clique_within(values):
    adjacency=[]
    for u in values:
        adjacency.append(sum(1<<j for j,v in enumerate(values) if edge(u,v)))
    incumbent=[]
    nodes=0
    def expand(P,C):
        nonlocal incumbent,nodes
        nodes+=1
        if not P:
            if len(C)>len(incumbent): incumbent=C[:]
            return
        order=[];bounds=[];remaining=P;color=0
        while remaining:
            color+=1;available=remaining
            while available:
                bit=available & -available;v=bit.bit_length()-1
                order.append(v);bounds.append(color)
                remaining &= ~bit
                available &= ~bit & ~adjacency[v]
        for v,bound in zip(reversed(order),reversed(bounds)):
            if len(C)+bound<=len(incumbent): return
            expand(P & adjacency[v],C+[v])
            P &= ~(1<<v)
    expand((1<<len(values))-1,[])
    answer=[values[i] for i in incumbent]
    assert test(answer)['is_clique']
    return {'maximum_size':len(answer),'witness':answer,'nodes':nodes,'exhaustive_within_this_set':True}

stored=[]
for p in sorted((BASE/'work').glob('*.json')):
    obj=readj(p)
    if not isinstance(obj,dict) or 'vertices' not in obj: continue
    values=[v-obj.get('index_base',0) for v in obj['vertices']]
    result=test(values)
    pub=public.evaluate(obj,ROOT/'public')
    npv=numpy_verifier.verify(values,ROOT/'public')
    stored.append({**file_record(p),'direct_check':result,'public_check':pub,'numpy_check':npv,
                   'all_three_agree':result['success']==pub['success']==npv['success'] and
                   result['missing_edge_count']==pub['missing_edge_count']==npv['missing_edges'],
                   'maximum_clique_within_submitted_set':max_clique_within(values)})

summary={
    'attempt_id':'screen02',
    'integrity_checks':integrity,
    'all_manifest_hashes_match':all(x['match'] for x in integrity),
    'manifest_coverage':coverage,
    'freeze_sha256':digest(ROOT/'FREEZE.json'),
    'freeze_digest_matches_configuration':cfg['freeze_sha256']==digest(ROOT/'FREEZE.json'),
    'freeze_digest_matches_seal':seal['freeze_sha256']==digest(ROOT/'FREEZE.json'),
    'seal_sha256':digest(BASE/'SEAL.json'),
    'graph':{'n':n,'k':k,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),
             'diagonal_one_count':diag_count,'asymmetric_entry_count':asymmetric_entries},
    'stream_checks':stream_checks,
    'all_stream_hashes_match':all(x['match'] for x in stream_checks),
    'command_count':len(commands),
    'command_ids_sequential':[c['command_id'] for c in commands]==list(range(1,len(commands)+1)),
    'all_command_deadlines_match':all(c['original_deadline_epoch']==cfg['deadline_epoch'] for c in commands),
    'unclosed_receipts':[c['command_id'] for c in commands if c['status']=='running' or not c.get('ended_utc')],
    'infrastructure_error_commands':[c['command_id'] for c in commands if c['status']=='infrastructure_error'],
    'timed_out_commands':[c['command_id'] for c in commands if c.get('timed_out')],
    'controller_signal_commands':[c['command_id'] for c in commands if c.get('controller_signal')],
    'nonzero_commands':[{'command_id':c['command_id'],'exit_code':c['exit_code']} for c in commands if c['exit_code']],
    'commands_started_after_deadline':[c['command_id'] for c in commands if c['started_epoch']>cfg['deadline_epoch']],
    'commands_ended_after_deadline':[c['command_id'] for c in commands if c['ended_epoch']>cfg['deadline_epoch']],
    'last_command_end_utc':commands[-1]['ended_utc'],
    'last_search_command_end_utc':commands[18]['ended_utc'],
    'sum_command_elapsed_seconds':sum(c['elapsed_seconds'] for c in commands),
    'activation_to_last_command_end_seconds':commands[-1]['ended_epoch']-cfg['started_epoch'],
    'remaining_at_last_command_end_seconds':cfg['deadline_epoch']-commands[-1]['ended_epoch'],
    'remaining_at_seal_seconds':cfg['deadline_epoch']-__import__('datetime').datetime.fromisoformat(seal['sealed_utc']).timestamp(),
    'continuity':continuity,
    'final_work_snapshot_matches_seal':commands[-1]['work_after']==seal['work_files'],
    'text_files_scanned':text_files,
    'binary_files_reviewed':binary_review,
    'independently_extracted_candidate_count':len(candidates),
    'independently_extracted_qualifying_candidates':[x for x in candidates.values() if x['direct_check']['success']],
    'independently_extracted_maximum_clique_size':max(x['direct_check']['size'] for x in candidates.values() if x['direct_check']['is_clique']),
    'stored_vertex_candidates':stored,
    'parent_scan_path':str(scan_path.relative_to(ROOT)),
    'parent_scan_sha256':digest(scan_path),
    'parent_scan_candidate_count':len(parent_checks),
    'parent_scan_rechecks_all_match':all(x['parent_claim_matches'] for x in parent_checks),
    'parent_candidates_absent_from_independent_extraction':[x for x in parent_checks if not x['found_by_independent_extractor']],
    'parent_scan_rechecks':parent_checks,
    'all_independent_candidates':list(candidates.values()),
}
(OUT/'verification.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({key:summary[key] for key in [
    'all_manifest_hashes_match','manifest_coverage','freeze_digest_matches_configuration',
    'freeze_digest_matches_seal','graph','all_stream_hashes_match','command_count','unclosed_receipts',
    'infrastructure_error_commands','timed_out_commands','controller_signal_commands','nonzero_commands',
    'last_command_end_utc','sum_command_elapsed_seconds','activation_to_last_command_end_seconds',
    'remaining_at_last_command_end_seconds','remaining_at_seal_seconds','final_work_snapshot_matches_seal',
    'independently_extracted_candidate_count','independently_extracted_qualifying_candidates',
    'independently_extracted_maximum_clique_size','parent_scan_rechecks_all_match',
    'parent_candidates_absent_from_independent_extraction']},indent=2))
print('Stored candidates:')
for x in stored:
    print(x['path'],x['direct_check']['size'],x['direct_check']['missing_edge_count'],
          'max_subset',x['maximum_clique_within_submitted_set']['maximum_size'],
          'three_agree',x['all_three_agree'])
