#!/usr/bin/env python3
"""Clean-room reference replay. Only explicitly listed sources and public inputs enter the run."""
import os,sys,hashlib,json,shutil,tempfile,time,subprocess,platform
from pathlib import Path
from importlib.metadata import version
ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    start=time.monotonic()
    manifest=json.loads((ROOT/'freeze.json').read_text())
    for name,digest in {**manifest['public'],**manifest['oracle']}.items():
        if sha(ROOT/name)!=digest:raise ValueError('digest mismatch '+name)
    report={'python':platform.python_version(),'numpy':version('numpy'),'scipy':version('scipy'),
            'model':'deterministic reference program','freeze_sha256':sha(ROOT/'freeze.json')}
    src='solve.py calibrate.py field.py platefit.py f61.py optimize.py'.split()
    data='traces.npz input.json plate.npz plate.json'.split()
    env={**os.environ,'OPENBLAS_NUM_THREADS':'2','OMP_NUM_THREADS':'2','MKL_NUM_THREADS':'2'}
    env.pop('PYTHONPATH',None)
    with tempfile.TemporaryDirectory() as t:
        wd=Path(t);(wd/'input').mkdir()
        for name in src:shutil.copyfile(ROOT/'reference'/name,wd/name)
        for name in data:shutil.copyfile(ROOT/'public'/name,wd/'input'/name)
        report['solver_sources']=src;report['solver_inputs']=data
        def execpy(*args):
            when=time.monotonic()
            r=subprocess.run([sys.executable,'-B',*map(str,args)],cwd=wd,env=env,text=True,capture_output=True)
            if r.returncode:raise RuntimeError(r.stdout+'\n'+r.stderr)
            return r.stdout,time.monotonic()-when
        log,seconds=execpy('solve.py','input','generated.json')
        report.update(solve_seconds=seconds,log=log.splitlines())
        grade,seconds=execpy(ROOT/'public/check.py','generated.json')
        report.update(check_seconds=seconds,grade=json.loads(grade))
        if report['grade']['score']!=1:raise ValueError('reference rejected')
        report['equal_as_parsed_json']=json.loads((wd/'generated.json').read_text())==json.loads((ROOT/'reference/answer.json').read_text())
        report['elapsed_seconds']=time.monotonic()-start
        try:
            import resource
            report['children_max_rss_platform_units']=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
            report['affinity_count']=len(os.sched_getaffinity(0))
            report['virtual_address_limit']=resource.getrlimit(resource.RLIMIT_AS)[0]
        except (ImportError,AttributeError):pass
        print(json.dumps(report,indent=2))
if __name__=='__main__': main()
