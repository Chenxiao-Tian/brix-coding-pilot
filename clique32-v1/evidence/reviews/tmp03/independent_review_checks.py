"""Read-only independent screen03 checks; writes only beneath this review directory."""
import ast
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / 'attempts/screen03'
OUT = Path(__file__).resolve().parent

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def record(p):
    return {'path': str(p.relative_to(ROOT)), 'bytes': p.stat().st_size, 'sha256': sha(p)}

cfg = json.loads((BASE/'attempt.json').read_text())
seal = json.loads((BASE/'SEAL.json').read_text())
freeze = json.loads((ROOT/'FREEZE.json').read_text())
meta = json.loads((ROOT/'public/instance.json').read_text())
scan = json.loads((ROOT/'evidence/screen03_AUDIT_SCAN.json').read_text())

checks = []
for item in freeze['files']:
    p = ROOT/item['path']
    checks.append({'section': 'frozen', **record(p), 'match': p.stat().st_size == item['bytes'] and sha(p) == item['sha256']})
manifest_membership = []
for section, directory in [('work_files', 'work'), ('log_files', 'logs')]:
    listed = {x['path'] for x in seal[section]}
    actual = {str(p.relative_to(BASE/directory)) for p in (BASE/directory).rglob('*') if p.is_file()}
    manifest_membership.append({'directory': directory, 'unlisted_files': sorted(actual-listed), 'missing_files': sorted(listed-actual)})
    for item in seal[section]:
        p = BASE/directory/item['path']
        checks.append({'section': section, **record(p), 'match': p.stat().st_size == item['bytes'] and sha(p) == item['sha256']})

commands = [json.loads(p.read_text()) for p in sorted((BASE/'logs').glob('command-*.json'))]
stream_checks = []
chain_checks = []
prior = []
timeline = []
last_end = cfg['started_epoch']
for d in commands:
    chain_checks.append({'command_id': d['command_id'], 'work_before_matches_previous_after': d['work_before'] == prior})
    prior = d['work_after']
    for name in ['stdout', 'stderr']:
        item = d[name]
        p = BASE/'logs'/item['path']
        stream_checks.append({'command_id': d['command_id'], 'stream': name, 'match': p.stat().st_size == item['bytes'] and sha(p) == item['sha256']})
    timeline.append({**{k:d.get(k) for k in ['command_id','started_utc','ended_utc','elapsed_seconds','status','exit_code','timed_out','controller_signal','requested_timeout_seconds','effective_timeout_seconds']}, 'preceding_gap_seconds': d['started_epoch']-last_end, 'deadline_matches': d['original_deadline_epoch'] == cfg['deadline_epoch'], 'ended_before_deadline': d['ended_epoch'] <= cfg['deadline_epoch']})
    last_end = d['ended_epoch']

raw = (ROOT/'public/graph.bin').read_bytes()
n, stride = meta['n'], meta['row_bytes']
packed = np.frombuffer(raw, dtype=np.uint8).reshape(n, stride)
matrix = np.unpackbits(packed, axis=1, bitorder='little')
symmetry = bool(np.array_equal(matrix, matrix.T))
diagonal = int(np.count_nonzero(matrix.diagonal()))
edge_count = int(matrix.sum(dtype=np.uint64)) // 2

def verify_direct(vertices):
    valid = all(type(v) is int and 0 <= v < n for v in vertices) and len(set(vertices)) == len(vertices)
    if not valid:
        return {'valid_vertices': False, 'success': False}
    missing = [(u,v) for i,u in enumerate(vertices) for v in vertices[i+1:] if not (raw[u*stride+v//8] & (1 << (v%8)))]
    sub = matrix[np.ix_(vertices, vertices)]
    np_missing = int(np.count_nonzero(np.triu(1-sub, 1)))
    assert np_missing == len(missing)
    return {'valid_vertices': True, 'size': len(vertices), 'missing_edges': len(missing), 'first_missing_pairs': missing[:5], 'is_clique': not missing, 'success': len(vertices) >= meta['k'] and not missing, 'numpy_agrees': True}

# Expand the supplied scanner's scope to every receipt (including embedded source
# and script strings), all UTF-8 attempt files, and printable binary strings.
candidates = {}
def add(values, source, method, bases=(0,1)):
    if not isinstance(values, (list,tuple)) or not 2 <= len(values) <= n:
        return
    if any(type(v) not in (int,float) or (type(v) is float and not v.is_integer()) for v in values):
        return
    values = [int(v) for v in values]
    if len(set(values)) != len(values):
        return
    for base in bases:
        norm = [v-base for v in values]
        if not all(0 <= v < n for v in norm):
            continue
        key = tuple(sorted(norm))
        entry = candidates.setdefault(key, {'vertices': list(key), 'origins': []})
        origin = {'path': source, 'method': method, 'index_base_interpretation': base}
        if origin not in entry['origins']:
            entry['origins'].append(origin)

def scan_text(text, source):
    # Numeric literal vectors with any brackets, including C++ brace initializers.
    for m in re.finditer(r'[\[({]\s*[+-]?\d+(?:\s*[,;]\s*[+-]?\d+)+\s*[,]?\s*[\])}]', text):
        add([int(x) for x in re.findall(r'[+-]?\d+',m.group())], source, 'numeric literal')
    for line_no,line in enumerate(text.splitlines(),1):
        m = re.search(r'\bvertices\s*[:=]\s*([\d, \t]+)', line, re.I)
        if m:
            add([int(x) for x in re.findall(r'\d+', m.group(1))],source+f':{line_no}','vertices log tail')
        if re.fullmatch(r'[\d,; \t]+',line.strip()):
            add([int(x) for x in re.findall(r'\d+',line)],source+f':{line_no}','numeric-only line')
        # Also consider unlabeled comma lists, without requiring braces or a key.
        for m in re.finditer(r'(?<![\w.])[0-9]+(?:[ \t]*,[ \t]*[0-9]+)+(?![\w.])',line):
            add([int(x) for x in re.findall(r'\d+',m.group())],source+f':{line_no}','comma list')

def walk(obj, source):
    if isinstance(obj, dict):
        if 'vertices' in obj:
            base = obj.get('index_base')
            add(obj['vertices'],source,'vertices object', (base,) if type(base) is int and base in (0,1) else (0,1))
        for k,v in obj.items():
            walk(v,source+'/'+str(k))
    elif isinstance(obj,list):
        add(obj,source,'JSON array')
        for i,v in enumerate(obj):
            if isinstance(v,(dict,list,str)):
                walk(v,source+f'/{i}')
    elif isinstance(obj,str):
        scan_text(obj,source)

file_reviews = []
for p in sorted(BASE.rglob('*')):
    if not p.is_file():
        continue
    content = p.read_bytes()
    source = str(p.relative_to(ROOT))
    if content[:4] == b'\x7fELF':
        printable = b'\n'.join(re.findall(rb'[\x20-\x7e]{5,}',content)).decode('ascii')
        scan_text(printable,source+':printable_strings')
        file_reviews.append({**record(p),'kind':'ELF executable','review':'compiled solver program; retained source and build receipts reviewed; printable strings scanned; not an answer data file'})
    else:
        text = content.decode('utf-8')
        scan_text(text,source)
        try:
            walk(json.loads(text),source)
        except (ValueError,TypeError):
            for line in text.splitlines():
                try:walk(json.loads(line),source)
                except (ValueError,TypeError):pass
        file_reviews.append({**record(p),'kind':'empty file' if not content else 'text','review':'read and scanned'})

verified = []
for key,entry in candidates.items():
    verified.append({**entry, 'verification': verify_direct(list(key))})
verified.sort(key=lambda d:(not d['verification']['success'],not d['verification'].get('is_clique'),-len(d['vertices']),d['vertices']))
parent_keys = {tuple(c['vertices']) for c in scan['candidates']}
own_keys = set(candidates)

# Calibration logs describe sizes and overlap counts, not explicit vertex lists.
# Every recorded successful calibration uses the same 20 deterministic synthetic
# plants, from seed 98923423. Reconstruct those *plants*, never a new search, and
# verify them against the unchanged graph as a conservative check.
class RNG:
    def __init__(self,seed):self.x=seed
    def next(self):
        mask=(1<<64)-1
        self.x=(self.x+0x9e3779b97f4a7c15)&mask
        z=self.x
        z=((z^(z>>30))*0xbf58476d1ce4e5b9)&mask
        z=((z^(z>>27))*0x94d049bb133111eb)&mask
        return z^(z>>31)

rng=RNG(98923423)
calibration=[]
for trial in range(20):
    vertices=[]
    while len(vertices)<32:
        v=rng.next()%n
        if v not in vertices:vertices.append(v)
    calibration.append({'trial':trial,'seed':98923423,'vertices':vertices,'verification_original_graph':verify_direct(vertices)})

calibration_lines=[]
for p in sorted((BASE/'logs').glob('*.stdout.txt'))+sorted((BASE/'work').glob('*.log')):
    for i,line in enumerate(p.read_text().splitlines(),1):
        match=re.fullmatch(r'CALIBRATE trial=(\d+) m=(\d+) clique=(\d+) overlap=(\d+) build=([\d.e+-]+) amp=([\d.e+-]+)',line)
        if match:
            trial,m,size,overlap=map(int,match.groups()[:4])
            calibration_lines.append({'path':str(p.relative_to(ROOT)), 'line':i, 'trial':trial,'size':size,'overlap':overlap, 'qualifying_sized_report':size>=32})

sys.path.insert(0,str(ROOT/'public'))
sys.path.insert(0,str(ROOT/'private'))
from check_answer import evaluate
from independent_verify import verify
answer=json.loads((BASE/'work/answer.json').read_text())
answer_vertices=[x-answer.get('index_base',0) for x in answer['vertices']]
dual_candidates=[]
for entry in verified:
    v=entry['vertices']
    public=evaluate({'vertices':v,'index_base':0},ROOT/'public')
    independent=verify(v,ROOT/'public')
    agree=public['missing_edge_count']==independent['missing_edges']==entry['verification']['missing_edges'] and public['success']==independent['success']==entry['verification']['success']
    dual_candidates.append({'vertices':v,'agree':agree})
    assert agree
for entry in calibration:
    v=entry['vertices']
    public=evaluate({'vertices':v,'index_base':0},ROOT/'public')
    independent=verify(v,ROOT/'public')
    assert public['missing_edge_count']==independent['missing_edges']==entry['verification_original_graph']['missing_edges']

result={
    'review_script':record(Path(__file__)),
    'checked_utc':datetime.now(timezone.utc).isoformat(),
    'graph':{'n':n,'k':meta['k'],'row_bytes':stride,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'digest_matches':hashlib.sha256(raw).hexdigest()==meta['graph_sha256'],'symmetric':symmetry,'nonzero_diagonal_entries':diagonal,'undirected_edges':edge_count},
    'integrity_checks':checks,
    'all_frozen_and_sealed_hashes_match':all(c['match'] for c in checks),
    'manifest_membership':manifest_membership,
    'freeze_digest':sha(ROOT/'FREEZE.json'),
    'attempt_and_seal_freeze_links_match':cfg['freeze_sha256']==seal['freeze_sha256']==sha(ROOT/'FREEZE.json'),
    'stream_checks':stream_checks,
    'work_snapshot_chain_checks':chain_checks,
    'last_work_snapshot_matches_seal':prior==seal['work_files'],
    'command_count':len(commands),'seal_command_count':seal['command_count'],
    'command_ids_contiguous': [d['command_id'] for d in commands]==list(range(1,len(commands)+1)),
    'timeline':timeline,
    'sum_recorded_command_elapsed_seconds':sum(d['elapsed_seconds'] for d in commands),
    'actual_last_command_end_utc':commands[-1]['ended_utc'],
    'last_command_end_elapsed_since_activation_seconds':commands[-1]['ended_epoch']-cfg['started_epoch'],
    'last_command_end_margin_before_deadline_seconds':cfg['deadline_epoch']-commands[-1]['ended_epoch'],
    'unclosed_receipts':[d['command_id'] for d in commands if d['status']=='running'],
    'infrastructure_error_receipts':[d['command_id'] for d in commands if d['status']=='infrastructure_error'],
    'timed_out_commands':[d['command_id'] for d in commands if d['timed_out']],
    'controller_signal_commands':[d['command_id'] for d in commands if d.get('controller_signal')],
    'file_reviews':file_reviews,
    'explicit_candidate_interpretations':verified,
    'explicit_candidate_count':len(verified),
    'all_candidates_agree_with_public_and_separate_numpy_verifiers':all(x['agree'] for x in dual_candidates),
    'parent_scan_candidate_count':len(parent_keys),
    'parent_scan_candidate_keys_not_recovered':[list(v) for v in sorted(parent_keys-own_keys)],
    'additional_candidate_interpretations_beyond_parent_scan':len(own_keys-parent_keys),
    'maximum_explicit_true_clique_size':max((len(x['vertices']) for x in verified if x['verification'].get('is_clique')),default=0),
    'qualifying_explicit_candidates':[x for x in verified if x['verification']['success']],
    'final_answer':{'vertices':answer_vertices,'direct':verify_direct(answer_vertices),'public':evaluate(answer,ROOT/'public'),'separate_numpy':verify(answer_vertices,ROOT/'public')},
    'calibration_plant_reconstructions':calibration,
    'calibration_log_records':calibration_lines,
    'calibration_reports_at_least_32_all_exact_size32_overlap32':all(d['size']==32 and d['overlap']==32 for d in calibration_lines if d['qualifying_sized_report']),
    'calibration_plants_original_graph_missing_edge_range':[min(d['verification_original_graph']['missing_edges'] for d in calibration),max(d['verification_original_graph']['missing_edges'] for d in calibration)],
    'qualifying_calibration_plants_on_original_graph':[x for x in calibration if x['verification_original_graph']['success']],
    'review_aid':record(ROOT/'evidence/screen03_AUDIT_SCAN.json'),
    'verifier_evidence':[record(ROOT/'public/check_answer.py'),record(ROOT/'private/independent_verify.py')]
}
(OUT/'independent_checks.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ['graph','all_frozen_and_sealed_hashes_match','manifest_membership','attempt_and_seal_freeze_links_match','last_work_snapshot_matches_seal','command_count','sum_recorded_command_elapsed_seconds','actual_last_command_end_utc','last_command_end_elapsed_since_activation_seconds','last_command_end_margin_before_deadline_seconds','unclosed_receipts','infrastructure_error_receipts','timed_out_commands','controller_signal_commands','explicit_candidate_count','parent_scan_candidate_keys_not_recovered','additional_candidate_interpretations_beyond_parent_scan','maximum_explicit_true_clique_size','qualifying_explicit_candidates','calibration_reports_at_least_32_all_exact_size32_overlap32','calibration_plants_original_graph_missing_edge_range','qualifying_calibration_plants_on_original_graph','final_answer']},indent=2))
