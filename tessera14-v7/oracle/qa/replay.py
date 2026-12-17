"""Verify online dependencies are unnecessary in a clean working copy."""
import subprocess, time, resource, tempfile, json, shutil, hashlib
from pathlib import Path
def run(src):
    with tempfile.TemporaryDirectory() as td:
        wd=Path(td)
        for f in ('run.sh','public/planes.txt','public/check.cpp','reference/solve.cpp','reference/labels.hpp','reference/split.hpp'):
            (wd/f).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(src/f,wd/f)
        def limits():resource.setrlimit(resource.RLIMIT_AS,(2**31,2**31))
        start=time.monotonic()
        r=subprocess.run(['sh','run.sh','work'],cwd=wd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=limits,check=True)
        elapsed=time.monotonic()-start
        ans=(wd/'work/answer.txt').read_bytes()
        assert ans==(src/'answer.txt').read_bytes()
        print(json.dumps(dict(wall_seconds=round(elapsed,3),answer_sha256=hashlib.sha256(ans).hexdigest(),input_sha256=hashlib.sha256((wd/'public/planes.txt').read_bytes()).hexdigest(),public=json.loads(r.stdout.decode().splitlines()[0]),trace=r.stderr.decode().splitlines(),max_rss_KiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,compiler=subprocess.check_output(['g++','--version']).decode().splitlines()[0],cpu_affinity=sorted(__import__('os').sched_getaffinity(0)),per_process_RLIMIT_AS=2**31),indent=2))
if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]))
