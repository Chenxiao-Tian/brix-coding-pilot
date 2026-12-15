"""Replay the public solver with and without basis changes. Linux, Python 3.11+."""
import os
for v in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:
    os.environ[v]='1'
from pathlib import Path
import argparse, sys, time, json, tempfile, shutil, hashlib, subprocess, resource
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'public'))
from check import check as grade
from crosscheck import check as independently

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def limits():
    os.sched_setaffinity(0,sorted(os.sched_getaffinity(0))[-2:])
    resource.setrlimit(resource.RLIMIT_AS, (2 << 30,2 << 30))

def solve(instance,answer):
    # Only the public matrix and the program are staged here. No answer,
    # generator, seed or project imports in the solver's run directory.
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        shutil.copyfile(instance,t/'input.json')
        shutil.copyfile(ROOT/'reference/solve.py',t/'solve.py')
        start = time.perf_counter()
        proc = subprocess.run([sys.executable,'-I','-B','solve.py','input.json','out.json'],
            cwd=t,capture_output=True,text=True,timeout=180,preexec_fn=limits)
        elapsed = time.perf_counter()-start
        if proc.returncode:
            raise RuntimeError(proc.stderr)
        shutil.copyfile(t/'out.json',answer)
    d = json.loads(instance.read_bytes())
    result = json.loads(answer.read_bytes())
    first,second = grade(d,result),independently(d,result)
    assert first['ok'] and all(first[k]==second[k] for k in second)
    return dict(input_sha256=sha(instance),answer_sha256=sha(answer),
        elapsed_seconds=round(elapsed,4),public=first,independent=second,
        trace=proc.stderr.splitlines(),solver_sha256=sha(ROOT/'reference/solve.py'))

def transformed(d,rseed):
    # Independent GL changes, within-bundle scales of product one,
    # and optionally transposition of the whole reconstruction problem.
    rng = np.random.default_rng(rseed)
    n,p = d['n'],d['p']
    order = np.arange(n+1)
    scales = np.ones(n+1,dtype=np.int64)
    g = d.copy()
    for side in 'AB':
        x = np.array(d[side],dtype=np.int64)[order]
        k = x.shape[1]
        unit = np.eye(k,dtype=np.int64)
        lower = np.tril(rng.integers(p,size=(k,k)),-1)+unit
        upper = np.triu(rng.integers(p,size=(k,k)),1)+unit
        a = rng.integers(1,p,size=((n+1)//6,6))
        prod = np.ones(len(a),dtype=np.int64)
        for j in range(5):
            prod = (prod*a[:,j])%p
        a[:,5] = [pow(int(t),-1,p) for t in prod]
        a = a.ravel() if side=='A' else a.T.ravel()
        scales = scales*a%p
        g[side] = ((((x @ lower)%p @ upper)%p)*a[:,None]%p).tolist()
    if rseed%2==0:
        g['A'],g['B']=g['B'],g['A']
    def back(sol):
        return dict(terms=[[int(order[i]),(int(scales[i])*w*pow(int(scales[0]),-1,p))%p]
                           for i,w in sol['terms']])
    return g,back

def run(dest,extra=True):
    dest.mkdir(parents=True,exist_ok=True)
    x = ROOT/'public/instance.json'
    d = json.loads(x.read_bytes())
    known = dest/'oracle_answer.json'
    t = solve(x,known)
    print('base',t['elapsed_seconds'],t['public'],flush=True)
    detail = dict(base=t,transformed=[],fresh=[],environment=dict(
        python=sys.version.split()[0],numpy=np.__version__,cpus=sorted(os.sched_getaffinity(0))[-2:],
        as_per_process_bytes=2 << 30))
    with tempfile.TemporaryDirectory() as tmp:
        temp = Path(tmp)
        fresh,ans,wit = [temp/f for f in ('in.json','out.json','construction.json')]
        def generate(seed):
            subprocess.run([sys.executable,'-B',str(ROOT/'reference/generate.py'),str(seed),
                            str(fresh),'--indices',str(wit)],check=True)
        generate(int((ROOT/'reference/seed.txt').read_text()))
        assert fresh.read_bytes()==x.read_bytes()
        detail['generation_matches'] = True
        detail['support_matches_design'] = [i for i,w in json.loads(known.read_bytes())['terms']]==json.loads(wit.read_bytes())
        assert detail['support_matches_design']
        if extra:
            for r in (17,84,906):
                g,back = transformed(d,r)
                fresh.write_text(json.dumps(g,separators=(',',':'))+'\n')
                res = solve(fresh,ans)
                res['transform_seed'] = r
                res['transposed'] = r%2==0
                answer = back(json.loads(ans.read_bytes()))
                res['back_check'] = grade(d,answer)
                assert res['back_check']['ok'] and independently(d,answer)['ok']
                detail['transformed'].append(res)
                print('transform',r,res['elapsed_seconds'],res['back_check'],flush=True)
            for seed in range(202612151,202612161):
                generate(seed)
                res = solve(fresh,ans)
                res['fresh_seed'] = seed
                res['support_matches_design'] = [i for i,w in json.loads(ans.read_bytes())['terms']]==json.loads(wit.read_bytes())
                detail['fresh'].append(res)
                print('fresh',seed,res['elapsed_seconds'],res['public'],flush=True)
    (dest/'oracle_replays.json').write_text(json.dumps(detail,indent=2)+'\n')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('destination',type=Path)
    ap.add_argument('--base-only',action='store_true')
    args=ap.parse_args()
    run(args.destination,not args.base_only)
