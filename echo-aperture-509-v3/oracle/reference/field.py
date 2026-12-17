"""Dense linear algebra modulo 509. Binary64 is exact for these bounded integer operations."""
import numpy as np
from itertools import combinations_with_replacement as cwr
from functools import lru_cache
from math import factorial,prod
P=509
@lru_cache(None)
def mons(k):
    return list(cwr(range(8),k))
def basis(ds):
    return sum([mons(k) for k in ds],[])
def evaluate(a,m):
    a=np.asarray(a,dtype=np.int64)
    B=np.ones((len(a),len(m)),np.float64)
    for j,t in enumerate(m):
        v=np.ones(len(a),np.int64)
        for i in t:v=(v*a[:,i])%P
        B[:,j]=v
    return B
def residue(x):
    return x - P*np.floor(x/P)
def reduce(a,stop=None,block=72):
    """First eligible pivot, column order unchanged. Row-echelon plus reverse block pass."""
    a=np.array(a,dtype=np.float64,order='C',copy=True)
    m,n=a.shape
    if stop is None:stop=n
    i=0; j=0; piv=[]; groups=[]
    while i<m and j<stop:
        r=i
        h=min(stop,j+block)
        # Pivot using a narrow copy. Track row swaps in the full width.
        slab=a[i:,j:h].copy()
        while j<h and i<m:
            d=i-r; z=slab.shape[1]-(h-j)
            s=residue(slab[d:,z])
            nz=np.flatnonzero(s)
            if nz.size:
                k=nz[0]+d
                if k!=d:
                    a[[i,r+k]]=a[[r+k,i]]
                    slab[[d,k]]=slab[[k,d]]
                t=residue(slab[d,z:]*pow(int(s[nz[0]]),-1,P))
                slab[d,z:]=t
                slab[d+1:,z:]-=residue(slab[d+1:,z,None])*t
                piv.append(j);i+=1
            j+=1
        if r==i:continue
        jj=piv[r:i]
        groups.append((r,i,jj))
        # Invert the small original pivot slab.
        b=np.concatenate((a[r:i,jj],np.eye(i-r)),axis=1)
        for l in range(i-r):
            b[l]=residue(b[l]*pow(int(b[l,l])%P,-1,P))
            w=residue(b[:,l].copy());w[l]=0
            b-=w[:,None]*b[l]
        top=residue(residue(b[:,i-r:])@a[r:i,jj[0]:])
        a[r:i,jj[0]:]=top
        if i<m:
            mat=np.ascontiguousarray(a[i:,jj])
            for z in range(i,m,512):
                sec=a[z:z+512,jj[0]:]
                sec[:]=residue(sec-mat[z-i:z-i+len(sec)]@top)
    free=np.ones(n,bool);free[piv]=False
    sol=a[:i,free].copy(order='C')
    for r,h,jj in groups[::-1]:
        if r: sol[:r]=residue(sol[:r]-a[:r,jj]@sol[r:h])
    return np.array(piv,dtype=int),np.flatnonzero(free),sol
def nullspace(a):
    p,f,s=reduce(a)
    k=np.zeros((len(f),a.shape[1]))
    k[:,f]=np.eye(len(f))
    k[:,p]=residue(-s.T)
    return k
def solve(a,b):
    m,n=a.shape
    assert m>=n
    b=np.asarray(b).reshape(m,-1)
    p,f,s=reduce(np.hstack((a,b)),n)
    assert len(p)==n,('rank',len(p),n)
    assert not residue(a@s-b).any(), 'inconsistent system'
    return s
def prolong(k,src,fac,dst):
    idx={x:i for i,x in enumerate(dst)}
    a=np.zeros((len(fac)*len(k),len(dst)))
    for i,t in enumerate(fac):
        js=[idx[tuple(sorted(x+t))] for x in src]
        a[i*len(k):(i+1)*len(k),js]=k
    return a
