"""Run the public-input solver on independently regenerated banks. Python 3.10+."""
from pathlib import Path
import json,sys,tempfile,subprocess,hashlib,time
root=Path(__file__).resolve().parents[1]
sha=lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory() as d:
    base=Path(d)
    for name,src in [('solve','reference/solve.cpp'),('check','public/check.cpp'),('audit','qa/audit.cpp')]:
        subprocess.run(['g++','-std=c++17','-O3','-march=native',root/src,'-o',base/name],check=True)
    for seed in [105910,342,1270,8191]:
        inp=base/'planes.txt'
        out=base/'answer.txt'
        subprocess.run([sys.executable,root/'reference/generate.py',inp,'--seed',str(seed)],check=True)
        if seed==105910: assert sha(inp)==sha(root/'public/planes.txt')
        t=time.perf_counter()
        with inp.open('rb') as fp, out.open('wb') as ans:
            log=subprocess.run([base/'solve'],stdin=fp,stdout=ans,stderr=subprocess.PIPE,check=True)
        if seed==105910: assert sha(out)==sha(root/'answer.txt')
        result={'seed':seed,'input_sha256':sha(inp),'answer_sha256':sha(out),
                'solve_seconds':round(time.perf_counter()-t,3),'trace':log.stderr.decode().splitlines()}
        for exe in ['check','audit']:
            result[exe]=json.loads(subprocess.check_output([base/exe,inp,out]))
        print(json.dumps(result,sort_keys=True),flush=True)
