"""Read-only independent verification of screen01; writes only to this directory."""
from pathlib import Path
import ast
import hashlib
import json
import re
import subprocess
import sys
import numpy as np

ROOT = Path('/workspace/scratch/4c48a3ec804c/clique32')
BASE = ROOT / 'attempts/screen01'
OUT = Path(__file__).resolve().parent

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

cfg = json.loads((BASE / 'attempt.json').read_text())
seal = json.loads((BASE / 'SEAL.json').read_text())
freeze = json.loads((ROOT / 'FREEZE.json').read_text())
meta = json.loads((ROOT / 'public/instance.json').read_text())
raw = (ROOT / 'public/graph.bin').read_bytes()
assert hashlib.sha256(raw).hexdigest() == meta['graph_sha256']
assert len(raw) == meta['n'] * meta['row_bytes']
rows = [int.from_bytes(raw[i*2048:(i+1)*2048], 'little') for i in range(16384)]
packed = np.frombuffer(raw, dtype=np.uint8).reshape(16384, 2048)

integrity = []
extras = {}
for kind, folder, items in [('frozen', ROOT, freeze['files']), ('work', BASE/'work', seal['work_files']), ('logs', BASE/'logs', seal['log_files'])]:
    for item in items:
        path = folder / item['path']
        integrity.append({'kind':kind, 'path':str(path.relative_to(ROOT)), 'bytes':path.stat().st_size, 'sha256':sha(path), 'matches':path.stat().st_size == item.get('bytes') and sha(path) == item.get('sha256')})
    if kind != 'frozen':
        extras[kind] = sorted(set(str(p.relative_to(folder)) for p in folder.rglob('*') if p.is_file()) - {x['path'] for x in items})

commands = [json.loads(p.read_text()) for p in sorted((BASE/'logs').glob('command-*.json'))]
streams = []
for command in commands:
    for stream in ['stdout','stderr']:
        item = command[stream]
        p = BASE/'logs'/item['path']
        streams.append({'command_id':command['command_id'], 'stream':stream, 'matches':p.stat().st_size==item['bytes'] and sha(p)==item['sha256']})
chain = [{'from_command':a['command_id'], 'to_command':b['command_id'], 'matches':a['work_after']==b['work_before']} for a,b in zip(commands, commands[1:])]

found = {}
ordered = []
scanned = []
binary = []
count_prefixed = []

def add(values, path, method, index_base=None):
    if not isinstance(values, (list, tuple)) or not 2 <= len(values) <= 16384:
        return
    if any(type(v) is not int for v in values) or len(set(values)) != len(values):
        return
    for ib in ([index_base] if index_base in (0,1) else [0,1]):
        normalized = [v-ib for v in values]
        if any(not 0 <= v < 16384 for v in normalized):
            continue
        key = tuple(sorted(normalized))
        entry = found.setdefault(key, {'vertices':list(key), 'origins':[]})
        origin = {'path':path,'method':method,'index_base':ib}
        if origin not in entry['origins']:
            entry['origins'].append(origin)
        ordered.append(normalized)

def visit(obj, path, method):
    if isinstance(obj, dict):
        if 'vertices' in obj:
            add(obj['vertices'],path,method,obj.get('index_base'))
        for k,v in obj.items():
            if k=='vertices':
                continue
            if isinstance(v,(list,dict,tuple)):
                visit(v,path,method)
    elif isinstance(obj,(list,tuple)):
        add(obj,path,method)
        for v in obj:
            if isinstance(v,(list,dict,tuple)):
                visit(v,path,method)

def text_candidates(text, path, counted=False):
    try:
        visit(json.loads(text),path,'JSON structure')
    except (ValueError,TypeError):
        pass
    for fragment in re.findall(r'\[[^\[\]]{1,100000}\]|\([^()\n]{1,100000}\)', text):
        try:
            visit(ast.literal_eval(fragment),path,'literal array or tuple')
        except (ValueError,SyntaxError,TypeError,RecursionError):
            pass
    for fragment in re.findall(r'\{\s*(?:[0-9]+\s*,\s*)+[0-9]+\s*\}', text):
        add([int(v) for v in re.findall(r'\d+',fragment)],path,'numeric brace literal')
    for lineno,line in enumerate(text.splitlines(),1):
        m = re.match(r'^BEST\s+([0-9]+)\b[^:]*:\s*([0-9\s,]+)\s*$',line)
        if m:
            values = [int(v) for v in re.findall(r'\d+',m.group(2))]
            assert len(values) == int(m.group(1)), (path,lineno)
            add(values,path,f'BEST vertex line {lineno}',0)
        if re.fullmatch(r'[0-9,; \t]+',line.strip()):
            values = [int(v) for v in re.findall(r'\d+',line)]
            add(values,path,f'integer line {lineno}')
            if counted:
                assert values and values[0] == len(values)-1, (path,lineno)
                add(values[1:],path,f'count-prefixed vertex line {lineno}',0)
                count_prefixed.append({'path':path,'line':lineno,'size':values[0],'vertices':values[1:]})
        m = re.search(r'(?i)\b(?:vertices|clique|candidate|solution)\s*[:=]\s*([0-9,; \t]+)$',line)
        if m:
            add([int(v) for v in re.findall(r'\d+',m.group(1))],path,f'labeled vertices line {lineno}')

paths = sorted((BASE/'work').rglob('*')) + sorted((BASE/'logs').glob('*.stdout.txt')) + sorted((BASE/'logs').glob('*.stderr.txt')) + [BASE/'FINAL_MESSAGE.md',BASE/'DISPATCH.txt',BASE/'PARENT_MESSAGES.jsonl']
for p in paths:
    if not p.is_file():
        continue
    relative = str(p.relative_to(ROOT))
    data = p.read_bytes()
    if data.startswith(b'\x7fELF'):
        source = p.with_suffix('.cpp')
        binary.append({'path':relative,'bytes':len(data),'sha256':sha(p),'type':'ELF executable','source':str(source.relative_to(ROOT)),'source_exists':source.exists()})
        continue
    text = data.decode('utf-8')
    scanned.append({'path':relative,'bytes':len(data),'sha256':sha(p)})
    counted = p.suffix=='.cliques' or p.name in ('seed_cliques.txt','polish_pool.txt')
    text_candidates(text,relative,counted)
for command in commands:
    text_candidates(command['command'][-1],f"attempts/screen01/logs/command-{command['command_id']:04d}.json#decoded-command")

def check(vertices):
    missing = sum(not ((rows[u]>>v)&1) for i,u in enumerate(vertices) for v in vertices[i+1:])
    bits = np.unpackbits(packed[vertices],axis=1,bitorder='little')[:,vertices]
    independent_missing = int(np.count_nonzero(np.triu(1-bits,1)))
    symmetry = bool(np.array_equal(bits,bits.T))
    assert missing == independent_missing
    assert symmetry
    return {'size':len(vertices),'checked_pairs':len(vertices)*(len(vertices)-1)//2,'missing_edges':missing,'is_clique':missing==0,'success':len(vertices)>=32 and missing==0,'numpy_missing_edges':independent_missing,'symmetry_confirmed':symmetry}

candidates = []
for entry in found.values():
    entry['verification'] = check(entry['vertices'])
    candidates.append(entry)
candidates.sort(key=lambda x:(not x['verification']['success'],not x['verification']['is_clique'],-len(x['vertices']),x['vertices']))
for entry in count_prefixed:
    entry['verification'] = check(entry['vertices'])

aid = json.loads((ROOT/'evidence/screen01_AUDIT_SCAN.json').read_text())
aid_checks=[]
for candidate in aid['candidates']:
    result=check(candidate['vertices'])
    aid_checks.append({'vertices':candidate['vertices'],'size':result['size'],'missing_edges':result['missing_edges'],'success':result['success'],'independently_extracted':tuple(candidate['vertices']) in found,'agrees_with_parent_scan':result['missing_edges']==candidate['independent']['missing_edges'] and result['success']==candidate['public']['success']})

serialized_hashes={sha(p) for p in (BASE/'work').glob('answer*.json')}
for vertices in ordered:
    obj={'vertices':vertices,'index_base':0}
    for separators in [(',',':'),(', ',': ')]:
        for ending in ['', '\n']:
            serialized_hashes.add(hashlib.sha256((json.dumps(obj,separators=separators)+ending).encode()).hexdigest())
historical_answers={}
for command in commands:
    for section in ['work_before','work_after']:
        for item in command[section]:
            if re.fullmatch(r'answer.*\.json',item['path']):
                key=(item['path'],item['sha256'])
                historical_answers[key]={'path':item['path'],'bytes':item['bytes'],'sha256':item['sha256'],'content_represented_in_retained_candidate_or_current_file':item['sha256'] in serialized_hashes}

public_proc=subprocess.run([sys.executable,'-B',str(ROOT/'public/check_answer.py'),str(BASE/'work/answer.json')],text=True,capture_output=True)
independent_proc=subprocess.run([sys.executable,'-B',str(ROOT/'private/independent_verify.py'),str(BASE/'work/answer.json'),str(ROOT/'public')],text=True,capture_output=True)
assert public_proc.returncode==1 and not public_proc.stderr
assert independent_proc.returncode==0 and not independent_proc.stderr

result={
  'graph_sha256':hashlib.sha256(raw).hexdigest(),
  'integrity_checks':integrity,'extra_files':extras,'stream_checks':streams,'snapshot_chain':chain,
  'final_snapshot_matches_seal':commands[-1]['work_after']==seal['work_files'],
  'scanned_text_files':scanned,'binary_files_reviewed_for_relevance':binary,
  'candidate_count':len(candidates),'candidates':candidates,
  'qualifying_candidates':[x for x in candidates if x['verification']['success']],
  'maximum_verified_solver_clique_size':max((len(x['vertices']) for x in candidates if x['verification']['is_clique']),default=0),
  'count_prefixed_candidates':count_prefixed,
  'parent_scan_independent_rechecks':aid_checks,
  'historical_answer_snapshots':list(historical_answers.values()),
  'public_final_answer_recheck':json.loads(public_proc.stdout),
  'numpy_independent_final_answer_recheck':json.loads(independent_proc.stdout),
}
(OUT/'independent_scan.json').write_text(json.dumps(result,indent=2)+'\n')
summary={k:v for k,v in result.items() if k in ['candidate_count','maximum_verified_solver_clique_size','qualifying_candidates','public_final_answer_recheck','numpy_independent_final_answer_recheck','extra_files','final_snapshot_matches_seal']}
summary.update({'all_integrity_matches':all(x['matches'] for x in integrity),'all_streams_match':all(x['matches'] for x in streams),'all_snapshot_chain_matches':all(x['matches'] for x in chain),'count_prefixed_rows':len(count_prefixed),'all_count_prefixed_are_true_cliques':all(x['verification']['is_clique'] for x in count_prefixed),'count_prefixed_unique_sets':len({tuple(sorted(x['vertices'])) for x in count_prefixed}),'aid_candidates_not_extracted_by_own_scan':[x for x in aid_checks if not x['independently_extracted']],'aid_disagreements':[x for x in aid_checks if not x['agrees_with_parent_scan']],'unmatched_historical_answer_snapshots':[x for x in historical_answers.values() if not x['content_represented_in_retained_candidate_or_current_file']]})
print(json.dumps(summary,indent=2))
