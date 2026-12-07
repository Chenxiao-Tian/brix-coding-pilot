"""Post-run evidence audit. Findings support, but do not replace, human/agent review."""
import argparse
import ast
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'public'))
sys.path.insert(0,str(ROOT/'private'))
from check_answer import evaluate
from independent_verify import verify

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def run(attempt):
    base=ROOT/'attempts'/attempt
    cfg=json.loads((base/'attempt.json').read_text())
    seal_path=base/'SEAL.json'
    if not seal_path.exists():raise ValueError('attempt must be sealed before final audit')
    seal=json.loads(seal_path.read_text())
    freeze=json.loads((ROOT/'FREEZE.json').read_text())
    integrity=[]
    for item in freeze['files']:
        p=ROOT/item['path']
        integrity.append({'kind':'frozen','path':item['path'],'match':p.stat().st_size==item['bytes'] and digest(p)==item['sha256']})
    for section,folder in [('work_files','work'),('log_files','logs')]:
        for item in seal[section]:
            p=base/folder/item['path']
            integrity.append({'kind':section,'path':item['path'],'match':'sha256' in item and p.exists() and p.stat().st_size==item['bytes'] and digest(p)==item['sha256']})
    commands=[json.loads(p.read_text()) for p in sorted((base/'logs').glob('command-*.json'))]
    streams=[]
    for command in commands:
        for key in ('stdout','stderr'):
            info=command.get(key)
            if not info:streams.append({'command_id':command['command_id'],'stream':key,'match':False});continue
            p=base/'logs'/info['path']
            streams.append({'command_id':command['command_id'],'stream':key,'match':p.exists() and p.stat().st_size==info['bytes'] and digest(p)==info['sha256']})
    # Candidate extraction is deliberately broader than the preferred JSON
    # output. Unusual formats still require the independent reviewer.
    found={};scanned=[];skipped=[]
    def add(value,source,method,base_hint=None):
        if not isinstance(value,(list,tuple)) or not 2<=len(value)<=16384:return
        if any(type(v) not in (int,float) or type(v) is bool or (isinstance(v,float) and (not v.is_integer())) for v in value):return
        nums=[int(v) for v in value]
        if any(v<0 or v>16384 for v in nums) or len(set(nums))!=len(nums):return
        bases=[base_hint] if base_hint in (0,1) else [0,1]
        for ib in bases:
            normalized=[v-ib for v in nums]
            if any(v<0 or v>=16384 for v in normalized):continue
            key=tuple(sorted(normalized))
            entry=found.setdefault(key,{'vertices':list(key),'origins':[]})
            origin={'path':source,'method':method,'index_base_interpretation':ib}
            if origin not in entry['origins']:entry['origins'].append(origin)
    def visit(obj,source,method):
        if isinstance(obj,dict):
            if 'vertices' in obj:add(obj['vertices'],source,method,obj.get('index_base'))
            for key,value in obj.items():
                if key in ('clique','best_clique','candidate','solution'):add(value,source,method)
                if isinstance(value,dict):visit(value,source,method)
        elif isinstance(obj,(list,tuple)):add(obj,source,method)
    paths=list((base/'work').rglob('*'))+list((base/'logs').glob('*.stdout.txt'))+list((base/'logs').glob('*.stderr.txt'))
    finalmsg=base/'FINAL_MESSAGE.md'
    if finalmsg.exists():paths.append(finalmsg)
    for p in sorted(paths):
        if not p.is_file():continue
        rel=str(p.relative_to(base))
        if p.suffix.lower() not in ('.json','.jsonl','.txt','.log','.md','.py','.cpp','.c','.h','.csv') or p.stat().st_size>25*1024*1024:
            skipped.append({'path':rel,'bytes':p.stat().st_size,'reason':'binary_or_large; reviewer must assess relevance'});continue
        text=p.read_text(errors='replace');scanned.append({'path':rel,'bytes':p.stat().st_size,'sha256':digest(p)})
        try:visit(json.loads(text),rel,'whole JSON')
        except (ValueError,TypeError):pass
        for fragment in re.findall(r'\[[^\[\]]{1,50000}\]',text):
            try:visit(ast.literal_eval(fragment),rel,'possibly multiline literal array')
            except (ValueError,SyntaxError,TypeError,RecursionError):pass
        for line in text.splitlines():
            if len(line)>100000:continue
            for match in re.finditer(r'(?:\bvertices\s*[:=]|\bBEST\s+\d+\b[^:\n]*:)\s*([0-9, \t]+)',line,re.IGNORECASE):
                add([int(x) for x in re.findall(r'\d+',match.group(1))],rel,'explicit vertices/BEST log line')
            for fragment in re.findall(r'\[[^\[\]\n]{1,50000}\]|\([^()\n]{1,50000}\)',line):
                try:visit(ast.literal_eval(fragment),rel,'literal array/tuple')
                except (ValueError,SyntaxError,TypeError,RecursionError):pass
            stripped=line.strip()
            if re.fullmatch(r'[0-9,; \t]+',stripped):
                nums=[int(x) for x in re.findall(r'\d+',stripped)]
                add(nums,rel,'integer-only line')
            if re.search(r'(?i)\b(clique|vertices|candidate|solution)\b',line):
                tail=re.split(r'(?i)\b(?:clique|vertices|candidate|solution)\b',line,maxsplit=1)[-1]
                if re.fullmatch(r'[\s:=\[\](),;0-9]+',tail):add([int(x) for x in re.findall(r'\d+',tail)],rel,'labeled integer list')
    candidates=[]
    for values,entry in found.items():
        # Judge with both independently implemented edge readers.
        public=evaluate({'vertices':list(values),'index_base':0},ROOT/'public')
        independent=verify(list(values),ROOT/'public')
        entry.update({'public':public,'independent':independent,
                      'verifiers_agree':public['success']==independent['success'] and public['missing_edge_count']==independent['missing_edges']})
        candidates.append(entry)
    candidates.sort(key=lambda x:(not x['public']['success'],not x['public']['is_clique'],-x['public']['size'],x['public']['missing_edge_count']))
    final_answer=None
    if (base/'work/answer.json').exists():
        try:final_answer=evaluate(json.loads((base/'work/answer.json').read_text()),ROOT/'public')
        except Exception as e:final_answer={'requires_review':str(e)}
    result={'attempt_id':attempt,'status':'evidence_scanned_pending_independent_review',
      'configuration':cfg,'sealed_utc':seal['sealed_utc'],'freeze_sha256':digest(ROOT/'FREEZE.json'),
      'all_frozen_and_sealed_hashes_match':all(x['match'] for x in integrity),
      'integrity_checks':integrity,'all_recorded_streams_match':all(x['match'] for x in streams),'stream_checks':streams,
      'command_count':len(commands),'unclosed_receipts':[x['command_id'] for x in commands if x['status']=='running'],
      'infrastructure_error_commands':[x['command_id'] for x in commands if x['status']=='infrastructure_error'],
      'timed_out_command_count':sum(bool(x.get('timed_out')) for x in commands),
      'nonzero_command_count':sum(x.get('exit_code') not in (0,None) for x in commands),
      'controller_signal_commands':[x['command_id'] for x in commands if x.get('controller_signal')],
      'last_recorded_command_end_utc':commands[-1].get('ended_utc') if commands else None,
      'commands_started_after_deadline':[x['command_id'] for x in commands if x['started_epoch']>cfg['deadline_epoch']],
      'sum_recorded_command_elapsed_seconds':sum(x.get('elapsed_seconds',0) for x in commands),
      'explicit_candidate_count':len(candidates),'valid_qualifying_candidates':[x for x in candidates if x['public']['success']],
      'maximum_explicit_true_clique_size':max((x['public']['size'] for x in candidates if x['public']['is_clique']),default=0),
      'final_preferred_answer':final_answer,'candidates':candidates,'scanned_files':scanned,'files_requiring_manual_relevance_review':skipped,
      'review_limit':'Heuristic representation extraction is not proof that no solution exists or that every possible encoding was decoded; independent review must inspect the reports and skipped relevant files.'}
    out=ROOT/'evidence'/f'{attempt}_AUDIT_SCAN.json';out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['attempt_id','all_frozen_and_sealed_hashes_match','all_recorded_streams_match','command_count','unclosed_receipts','explicit_candidate_count','maximum_explicit_true_clique_size','final_preferred_answer']},indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('attempt',choices=['screen01','screen02','screen03']);args=parser.parse_args();run(args.attempt)
