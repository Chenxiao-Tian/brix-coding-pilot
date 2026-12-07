#!/usr/bin/env python3
"""Frozen command recorder for scoped independent attempts. No model API tracing."""
import argparse
import fcntl
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PYTHON = '/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3'
RUNTIME = '/opt/codex/runtimes/codex-primary-runtime'
ATTEMPTS = {'screen01':[0,1], 'screen02':[2,3], 'screen03':[4,5], 'smoke':[6,7]}

def utc():
    return datetime.now(timezone.utc).isoformat()

def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

def write_json(path,obj):
    path=Path(path)
    temp=path.with_name(path.name+'.tmp')
    temp.write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
    temp.replace(path)

def snapshot(directory):
    out=[]
    for p in sorted(Path(directory).rglob('*')):
        if p.is_file() and not p.is_symlink():
            try: out.append({'path':str(p.relative_to(directory)),'bytes':p.stat().st_size,'sha256':digest(p)})
            except OSError as e: out.append({'path':str(p.relative_to(directory)),'error':str(e)})
    return out

def dirs(attempt):
    if attempt not in ATTEMPTS: raise ValueError('unknown attempt')
    base=ROOT/'attempts'/attempt
    work,log=base/'work',base/'logs'
    work.mkdir(parents=True,exist_ok=True)
    log.mkdir(parents=True,exist_ok=True)
    return base,work,log

def activate(attempt,budget):
    base,work,log=dirs(attempt)
    if (base/'attempt.json').exists(): raise ValueError('already activated; original clock cannot be reset')
    now=time.time()
    cfg={'attempt_id':attempt,'task_id':'brix-explicit-graph-clique32-v1.0',
         'started_utc':datetime.fromtimestamp(now,timezone.utc).isoformat(),
         'deadline_utc':datetime.fromtimestamp(now+budget,timezone.utc).isoformat(),
         'started_epoch':now,'deadline_epoch':now+budget,'budget_seconds':budget,
         'cpus':ATTEMPTS[attempt],'requested_model':'inherited parent deployment',
         'requested_reasoning_effort':'inherited parent setting','backend_identity_verified':False,
         'fork_turns':'none','numeric_token_cap':None,'status':'active',
         'freeze_sha256':digest(ROOT/'FREEZE.json')}
    write_json(base/'attempt.json',cfg)
    return cfg

def status(attempt):
    base,work,log=dirs(attempt)
    cfg=json.loads((base/'attempt.json').read_text())
    records=[json.loads(p.read_text()) for p in sorted(log.glob('command-*.json'))]
    return {'attempt':cfg,'now_utc':utc(),'remaining_seconds':max(0,cfg['deadline_epoch']-time.time()),
            'command_count':len(records),'running':[x['command_id'] for x in records if x['status']=='running']}

def seal(attempt):
    base,work,log=dirs(attempt)
    with (base/'execution.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        cfg=json.loads((base/'attempt.json').read_text())
        if cfg['status']=='sealed': return json.loads((base/'SEAL.json').read_text())
        records=[json.loads(p.read_text()) for p in sorted(log.glob('command-*.json'))]
        running=[x['command_id'] for x in records if x['status']=='running']
        if running: raise ValueError('unclosed command receipts: '+str(running))
        result={'attempt_id':attempt,'sealed_utc':utc(),'work_files':snapshot(work),
                'log_files':snapshot(log),'command_count':len(records),'unclosed_receipts':running,
                'freeze_sha256':digest(ROOT/'FREEZE.json')}
        write_json(base/'SEAL.json',result)
        cfg['status']='sealed';cfg['sealed_utc']=result['sealed_utc']
        write_json(base/'attempt.json',cfg)
        return result

def run(attempt,seconds,command):
    base,work,log=dirs(attempt)
    with (base/'execution.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        cfg=json.loads((base/'attempt.json').read_text())
        if cfg['status']!='active': raise ValueError('attempt is closed')
        remaining=cfg['deadline_epoch']-time.time()
        if remaining<=0: raise ValueError('original deadline has elapsed')
        duration=min(float(seconds),remaining)
        if duration<=0 or not command: raise ValueError('positive timeout and command required')
        idx=len(list(log.glob('command-*.json')))+1
        name=f'command-{idx:04d}'
        outpath,errpath=log/(name+'.stdout.txt'),log/(name+'.stderr.txt')
        rec={'attempt_id':attempt,'command_id':idx,'command':command,'status':'running',
             'started_utc':utc(),'started_epoch':time.time(),'requested_timeout_seconds':seconds,
             'effective_timeout_seconds':duration,'original_deadline_epoch':cfg['deadline_epoch'],
             'work_before':snapshot(work)}
        recordpath=log/(name+'.json')
        write_json(recordpath,rec)
        env={'PATH':str(Path(PYTHON).parent)+':/usr/local/bin:/usr/bin:/bin',
             'HOME':'/home/solver','LANG':'C.UTF-8','PYTHONPATH':'/task',
             'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'2','MKL_NUM_THREADS':'2',
             'VECLIB_MAXIMUM_THREADS':'2','NUMEXPR_NUM_THREADS':'2','PYTHONUNBUFFERED':'1'}
        cmd=['/usr/bin/taskset','-c',','.join(map(str,cfg['cpus'])),'/usr/bin/bwrap',
             '--die-with-parent','--unshare-pid','--new-session',
             '--ro-bind','/usr','/usr','--ro-bind','/bin','/bin',
             '--ro-bind','/lib','/lib','--ro-bind','/lib64','/lib64',
             '--ro-bind',RUNTIME,RUNTIME,'--proc','/proc','--dev','/dev','--tmpfs','/tmp',
             '--dir','/home/solver','--bind',str(work),'/work',
             '--ro-bind',str(ROOT/'public'),'/task','--chdir','/work','--']+command
        proc=None; interrupt=[None]; monotonic_start=time.monotonic()
        def handler(sig,frame):
            interrupt[0]=sig
        old={sig:signal.signal(sig,handler) for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP)}
        try:
            with outpath.open('wb') as stdout,errpath.open('wb') as stderr:
                proc=subprocess.Popen(cmd,stdout=stdout,stderr=stderr,env=env,start_new_session=True)
                rec['controller_pid']=os.getpid();rec['child_pid']=proc.pid
                write_json(recordpath,rec)
                timed_out=False
                while proc.poll() is None:
                    if interrupt[0] or time.monotonic()-monotonic_start>=duration:
                        timed_out=not bool(interrupt[0])
                        try: os.killpg(proc.pid,signal.SIGTERM)
                        except ProcessLookupError: pass
                        try: proc.wait(timeout=2)
                        except subprocess.TimeoutExpired:
                            try: os.killpg(proc.pid,signal.SIGKILL)
                            except ProcessLookupError: pass
                            proc.wait(timeout=5)
                        break
                    time.sleep(.05)
                rec.update({'exit_code':proc.returncode,'timed_out':timed_out,
                            'controller_signal':interrupt[0], 'status':'completed'})
        except BaseException as e:
            if proc and proc.poll() is None:
                try: os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError: pass
                proc.wait(timeout=5)
            rec.update({'status':'infrastructure_error','error':repr(e),
                        'exit_code':proc.returncode if proc else None})
        finally:
            for sig,fn in old.items(): signal.signal(sig,fn)
            rec.update({'ended_utc':utc(),'ended_epoch':time.time(),
                        'elapsed_seconds':time.monotonic()-monotonic_start,
                        'work_after':snapshot(work),
                        'stdout':{'path':outpath.name,'bytes':outpath.stat().st_size,'sha256':digest(outpath)},
                        'stderr':{'path':errpath.name,'bytes':errpath.stat().st_size,'sha256':digest(errpath)}})
            write_json(recordpath,rec)
        # Output is stored in full. Console tails keep long searches readable.
        for label,path in [('stdout',outpath),('stderr',errpath)]:
            data=path.read_bytes()
            if data:
                print(f'[{label}]',flush=True)
                print(data[-30000:].decode(errors='replace'),flush=True)
        print(json.dumps({k:rec[k] for k in ('attempt_id','command_id','status','exit_code','started_utc','ended_utc','elapsed_seconds')},sort_keys=True),flush=True)
        return rec

def main():
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest='mode',required=True)
    for mode in ('activate','status','seal'):
        s=sub.add_parser(mode);s.add_argument('attempt',choices=ATTEMPTS)
        if mode=='activate': s.add_argument('--budget',type=int,default=3600)
    s=sub.add_parser('run');s.add_argument('attempt',choices=ATTEMPTS);s.add_argument('--seconds',type=float,default=55)
    argv=sys.argv[1:]
    if '--' in argv:
        pos=argv.index('--');outer,command=argv[:pos],argv[pos+1:]
    else:
        outer,command=argv,[]
    a=p.parse_args(outer)
    if a.mode=='activate': result=activate(a.attempt,a.budget)
    elif a.mode=='status': result=status(a.attempt)
    elif a.mode=='seal': result=seal(a.attempt)
    else:
        run(a.attempt,a.seconds,command);return
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=='__main__': main()
