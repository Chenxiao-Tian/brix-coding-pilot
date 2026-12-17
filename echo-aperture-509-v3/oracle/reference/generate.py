"""Synthesize paired power traces via circular correlation of aggregated delay taps.
Generation-only inputs are segregated from the reference solver.
"""
import numpy as np
import json,sys
from pathlib import Path

def histogram(u,x,h):
    table=np.zeros((len(u),509),np.int64)
    idx=(u@x.T)*h[:,None]%509
    np.add.at(table,(np.arange(len(u))[:,None],idx),np.arange(1,27))
    a=np.fft.rfft(table,axis=1)
    c=np.fft.irfft(a.real**2+a.imag**2,n=509,axis=1)
    assert np.max(abs(c-np.rint(c)))<1e-6
    return np.rint(c[:,:255]).astype(np.int32)

def create(seed,dst,n=6700):
    dst=Path(dst);dst.mkdir(parents=True,exist_ok=True)
    a,b,c=np.random.SeedSequence(seed).spawn(3)
    x=np.random.default_rng(a).integers(0,509,(26,8))
    x[0]=0;x[1,0]=1
    h=np.random.default_rng(b).integers(1,255,n)
    rng=np.random.default_rng(c)
    u,v=rng.integers(0,509,(2,n,8))
    U=rng.integers(0,509,(3,8))
    d=histogram(u,x,h)-histogram(v,x,h)
    assert abs(d).max()<32768
    np.savez_compressed(dst/'traces.npz',u=u.astype('<i2'),v=v.astype('<i2'),D=d.astype('<i2'))
    (dst/'input.json').write_text(json.dumps({'frames':n,'states':U.tolist()},indent=2)+'\n')
    return x,h
if __name__=='__main__':
    create(int(sys.argv[1]),sys.argv[2])
