"""Optional post-freeze diagnostic. Never used to judge any submitted answer."""
from pathlib import Path
from math import comb
from itertools import product,combinations
import sys,json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'reference'))
from solve import mm,inv,P,exterior3,rref
import numpy as np


def keys(C,r,style):
    n,k = C.shape
    m = n//(2*r)
    if style=='consecutive':
        x = C.reshape(m,2*r,k)
    else:
        x = C.reshape(2*r,m,k).transpose(1,0,2)
    u = x.reshape(-1,r,k)
    if r==1:
        w = u[:,0,:]
    elif r==2:
        i,j = np.array(list(combinations(range(k),2))).T
        w = (u[:,0,i]*u[:,1,j]-u[:,0,j]*u[:,1,i])%P
    elif r==3:
        w = exterior3(x)
    else:
        raise ValueError('unexpected feasible dimension for this table')
    g = mm(w.T,w[np.arange(len(w))^1])
    y = mm(w,inv(g))
    z = (w*y).sum(1)%P
    a = (y[::2]*w[1::2]).sum(1)%P
    b = z[::2]*z[1::2]%P
    return set(zip(a,b))


def diagnose(data):
    a,b = [np.asarray(data[side],dtype=np.int64) for side in 'AB']
    assert data['p']==P
    n,k = a.shape
    styles = ['consecutive','interleaved']
    records = []
    for r in range(1,k//2+1):
        if n%(2*r) or comb(k,r)>n//r:
            continue
        lhs = {c:keys(a,r,c) for c in styles}
        rhs = {c:keys(b,r,c) for c in styles}
        for c,e in product(styles,repeat=2):
            records.append(dict(r=r,left=c,right=e,groups=n//(2*r),matched=len(lhs[c]&rhs[e])))
    # A calibration baseline uses the first 256 parties and no design knowledge.
    size=k*k
    v = (a[:size+1,:,None]*b[:size+1,None,:]%P).reshape(-1,size)
    R,piv = rref(np.column_stack((v[1:].T,v[0])),size)
    assert len(piv)==size
    w = R[:,-1]
    assert np.array_equal(w@v[1:]%P,v[0])
    return dict(baseline=dict(rank=len(piv),support=int(np.count_nonzero(w)),mismatches=0),
                families=records)

if __name__=='__main__':
    data = json.loads((ROOT/'public/instance.json').read_bytes())
    print(json.dumps(diagnose(data),indent=2))
