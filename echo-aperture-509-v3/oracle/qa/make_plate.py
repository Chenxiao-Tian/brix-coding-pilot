"""Rebuild balanced plate sweeps independent from fitting. QA only."""
import numpy as np,json,sys
from pathlib import Path

def histograms(U,R):
    w=np.vstack([R,(-R)%61]).astype('f')
    out=[]
    for i in range(0,len(U),32):
        q=U[i:i+32].astype('f')
        ids=(q@w.T).astype(np.int32)%61+61*np.arange(len(q),dtype=np.int32)[:,None]
        a=np.bincount(ids.ravel(),minlength=len(q)*61).reshape(-1,61)
        out.append(np.rint(np.fft.irfft(abs(np.fft.rfft(a))**2,n=61)).astype(np.int64))
    return np.vstack(out)

def inverse(A):
    n=len(A); a=np.column_stack((A%61,np.eye(n,dtype=np.int64)))
    for i in range(n):
        pivots=np.flatnonzero(a[i:,i])
        if not len(pivots):raise np.linalg.LinAlgError('singular modulo 61')
        j=i+pivots[0]
        a[[i,j]]=a[[j,i]]
        a[i]=a[i]*pow(int(a[i,i]),-1,61)%61
        col=a[:,i].copy();col[i]=0
        a=(a-col[:,None]*a[i])%61
    return a[:,n:]

def make(seed,root,n=18000,m=151,pair=9,single=23,nlines=37,orders=(3,5,7)):
    A,B,C=np.random.SeedSequence(seed).spawn(3)
    rng=np.random.default_rng(A)
    # The latent coordinate system requires an invertible Gram matrix.
    # Reject a singular basis before drawing any probe measurements.
    for draw in range(32):
        L=rng.integers(0,61,(m,8))
        try:metric=inverse(L.T@L)
        except np.linalg.LinAlgError:continue
        break
    else:raise RuntimeError('no invertible latent basis')
    if draw:print(f'plate seed {seed}: rejected {draw} singular Gram draw(s) before generation',file=sys.stderr)
    i,j=np.where(~np.eye(len(L),dtype=bool))
    core=np.vstack([L[i]+pair*L[j],L[i]-pair*L[j],single*L])%61
    # Nonlinear response of the common set of control modes.
    a,b=np.triu_indices(len(L),1)
    sel=rng.choice(len(a),nlines+6,replace=False)
    drive=L[a[sel]]+rng.choice([-1,1],(nlines+6,1))*L[b[sel]]
    proj=(drive@metric@L.T)%61
    # Exact lookup also supports stress tests at order 11 without int64 overflow.
    powers={k:np.array([pow(i,k,61) for i in range(61)]) for k in orders}
    modes=np.hstack([powers[k][proj]@L for k in orders])%61
    d=modes[:nlines]
    coupons=modes[nlines:]*rng.integers(1,61,(6,1))%61
    bias=np.pad(rng.integers(0,61,(nlines,16)),((0,0),(0,8)))
    lines=(bias[:,None,:]+np.arange(61)[None,:,None]*d[:,None,:]).reshape(-1,24)%61
    R=np.vstack([np.pad(core,((0,0),(0,16))),lines])
    assert len(np.unique(np.vstack([R,(-R)%61]),axis=0))==len(R)*2
    u,v=np.random.default_rng(B).integers(0,61,(2,n,24))
    gen=np.random.default_rng(C)
    h=gen.integers(1,31,n)
    gates=gen.integers(0,61,(3,26,24))
    D=histograms(u*h[:,None]%61,R)[:,:31]-histograms(v*h[:,None]%61,R)[:,:31]
    root=Path(root);root.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(root/'plate.npz',u=u.astype('i2'),v=v.astype('i2'),D=D)
    (root/'plate.json').write_text(json.dumps(dict(frames=n,paths=2*len(R),gates=gates.tolist(),coupons=coupons.tolist()))+'\n')
    return L,R,h,d,bias
if __name__=='__main__':make(int(sys.argv[1]),sys.argv[2])
