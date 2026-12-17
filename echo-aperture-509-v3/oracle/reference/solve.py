#!/usr/bin/env python3
"""Usage: python3 -B reference/solve.py public answer.json"""
import os,sys,json
from pathlib import Path
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='2'
import calibrate
if __name__=='__main__':
    src,dst=map(Path,sys.argv[1:])
    X,h=calibrate.run(src)
    from optimize import solve
    U=json.loads((src/'input.json').read_text())['states']
    import platefit
    B,hb=platefit.run(src)
    gates=json.loads((src/'plate.json').read_text())['gates']
    d=solve(X,U,B,gates)
    dst.write_text(json.dumps(dict(X=X.tolist(),strides=h.tolist(),plate=B.tolist(),steps=hb.tolist(),design=d),separators=(',',':'))+'\n')
    calibrate.log('taper and certificate ready')
