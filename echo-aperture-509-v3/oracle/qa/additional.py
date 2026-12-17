"""Fresh synthetic bench tests. Generation and fitting run in separate processes.
Run from any location. These tests have no role in the blind score.
"""
import sys,os,json,subprocess,tempfile,shutil,time,argparse
from pathlib import Path
for n in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[n]='2'
import numpy as np
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'reference'))
from generate import create
from make_plate import make

def norm(A):
    return {min(tuple(x),tuple((-x)%61)) for x in A}
def test(seed,**params):
    start=time.monotonic()
    with tempfile.TemporaryDirectory() as tmp:
        wd=Path(tmp)
        p=wd/'public'
        X,H=create(seed,p)
        _,R,h,_,_=make(100003+seed,p,**params)
        for name in ('check.py','plate.py','shape.py'):
            shutil.copyfile(base/'public'/name,p/name)
        for name in ('solve.py','field.py','f61.py','calibrate.py','platefit.py','optimize.py'):
            shutil.copyfile(base/'reference'/name,wd/name)
        out={'seed':seed,'plate_seed':100003+seed,'changes':params}
        def execpy(*args):
            r=subprocess.run([sys.executable,'-B',*args],cwd=wd,text=True,capture_output=True)
            if r.returncode:raise RuntimeError(r.stdout+'\n'+r.stderr)
            return r.stdout
        log=execpy('solve.py','public','ans.json')
        out['log']=log.splitlines()
        out['grade']=json.loads(execpy('public/check.py','ans.json'))
        ans=json.loads((wd/'ans.json').read_text())
        assert np.array_equal(X,ans['X']) and np.array_equal(H,ans['strides'])
        assert out['grade']['score']==1
        a=np.array(ans['steps'])
        factor=min(h[0]*pow(int(a[0]),-1,61)%61,-h[0]*pow(int(a[0]),-1,61)%61)
        assert np.all((a*factor-h)*(a*factor+h)%61==0)
        assert norm(R*factor%61)==norm(np.array(ans['plate']))
        out.update(array_recovered=True,plate_recovered_up_to_scale=True,scale=int(factor))
        out['seconds']=round(time.monotonic()-start,3)
        return out
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('seeds',nargs='*',type=int,default=[20261,20262,20263,20264,20265])
    bad=0
    for seed in parser.parse_args().seeds:
        try:r=test(seed)
        except Exception as ex:
            bad+=1
            r={'seed':seed,'error':repr(ex)}
        print(json.dumps(r),flush=True)
    sys.exit(int(bad!=0))
