"""Recover all controls from the two public data files, with no generator input."""
import time,sys,json
from pathlib import Path
import numpy as np
from field import *
def log(*args):
    print(f'{time.monotonic()-START:8.2f}s',*args,flush=True)

def double(m):
    return tuple(sorted(m+m))
def canonical(x):
    a=tuple(map(int,x%P))
    return min(a,tuple((-i)%P for i in a))
def expand(m):
    return factorial(len(m))//prod(factorial(m.count(i)) for i in set(m))
def sqrtq(v):
    for j in range(1,255):
        if j*j%P==int(v):return j
    raise ArithmeticError('nonresidue')
def unmix(u,v,D):
    r=np.arange(255,dtype=np.int64)
    T=np.column_stack([np.array([pow(int(i),k,P) for i in r]) for k in (2,4,6,8)])
    y=((D.astype(np.int64)@T)%P).astype(float)  # unordered pairs, one sign only
    q=evaluate(u,mons(2))-evaluate(v,mons(2))
    w=evaluate(u,mons(4))-evaluate(v,mons(4))
    left,right=np.triu_indices(q.shape[1])
    A=residue(np.column_stack((q[:,left]*q[:,right]*y[:,1,None],-w*y[:,0,None]**2)))
    # Reorder only for speed. Verify all equations when lifting Q.
    Z=nullspace(A[:1400])
    assert Z.shape==(1,A.shape[1]),Z.shape
    z=Z[0]
    assert not residue(A@z).any()
    B=np.zeros((36,36))
    B[left,right]=z[:len(left)]
    B=residue((B+B.T)*255)
    j=np.flatnonzero(B.diagonal())[0]
    coeff=B[j]
    assert not residue(np.outer(coeff,coeff)-B[j,j]*B).any()
    qval=residue(q@coeff)
    good=qval!=0
    # qval is proportional to the true quadratic. Choose the square class of the row scale.
    inv=np.array([0]+[pow(k,-1,P) for k in range(1,P)])
    h2=(y[:,0].astype(np.int64)*inv[qval.astype(int)])%P
    c=1 if pow(int(h2[good][0]),254,P)==1 else 2
    h2=(h2*c)%P
    assert all(pow(int(t),254,P)==1 for t in h2[good])
    out={():sum((i+1)*(j+1) for i in range(26) for j in range(i))%P}
    norm=inv[h2[good]]
    log('paired moments, rank-one lift',int(sum(good)),'usable frames')
    for j,k in enumerate((2,4,6,8)):
        M=mons(k)
        # interpolate normalized homogeneous differential responses
        a=evaluate(u[good],M)
        vg=v[good]
        for start in range(0,len(a),512):
            a[start:start+512]-=evaluate(vg[start:start+512],M)
        vals=(y[good,j].astype(int)*(norm**(j+1)))%P
        beta=solve(a,vals).ravel().astype(int)
        for t,b in zip(M,beta):
            out[t]=int(b)*pow(expand(t),-1,P)%P
        log('order',k,'coefficients',len(M))
        del a
    return out,h2

def separate(M):
    """Return left eigenrows of a split semisimple matrix; collisions retained as blocks."""
    n=len(M)
    def power(a,k):
        if k==1:return a
        b=power(a,k//2)
        b=residue(b@b)
        if k&1:b=residue(a@b)
        return b
    def split(A,W):
        if len(A)==1 or np.all(A==A[0,0]*np.eye(len(A))):
            yield W
            return
        I=np.eye(len(A))
        for shift in range(P):
            L=power(residue(A+shift*I),254)
            if np.all(L==L[0,0]*I):continue
            for z in (0,1,P-1):
                # Basis of this left invariant subspace in reduced row form
                B=nullspace(residue(L.T-z*I))
                if not len(B):continue
                p,f,C=reduce(B)
                B=np.empty_like(B)
                B[:,p]=np.eye(len(B));B[:,f]=C
                yield from split(residue(B@A[:,p]),residue(B@W))
            return
        raise ArithmeticError('unsplit block')
    yield from split(M,np.eye(n))

def points(m):
    even=basis([0,2,4])
    H=np.array([[m[tuple(sorted(a+b))] for b in even] for a in even])
    K=nullspace(H)
    assert K.shape==(42,367)
    odd=basis([1,3,5,7])
    A=prolong(K,even,basis([1,3]),odd)
    # Columns represent odd monomials in a 325-dimensional quotient.
    N=nullspace(A)
    del A
    assert len(N)==325
    js=reduce(N[:,:920])[0]
    assert len(js)==325
    rep=solve(N[:,js],N)
    log('quartic relations',len(K),'odd quotient',len(N))
    index={a:j for j,a in enumerate(odd)}
    groups=[np.eye(len(N))]
    for t in mons(2):
        cols=[index[tuple(sorted(odd[j]+t))] for j in js]
        B=rep[:,cols]
        new=[]
        for W in groups:
            if len(W)==1:
                new.append(W)
                continue
            # W is a basis of common left eigenspace. Compress this operator onto it.
            p,f,C=reduce(W)
            V=np.zeros_like(W)
            V[:,p]=np.eye(len(p))
            V[:,f]=C
            new.extend(residue(E@V) for E in separate(residue(V@B[:,p])))
        groups=new
        if len(groups)==325:break
    assert len(groups)==325
    y=residue(np.vstack(groups)@rep[:,:128]).astype(int)
    points=[]
    for row in y:
        i=np.flatnonzero(row[:8])[0]
        inv=pow(int(row[i]),-1,P)
        r=sqrtq(row[index[(i,i,i)]]*inv%P)
        points.append(canonical(row[:8]*inv*r))
    X=np.array(points)
    V=evaluate(X,even)
    assert not residue(K@V.T).any()
    weights=solve(V.T,np.array([m[t] for t in even])).ravel().astype(int)
    assert len(set(points))==325
    log('weighted difference vectors',len(points))
    return dict(zip(points,map(int,weights)))

def label(edges):
    # Use the edge of weight 1*2. Orient it arbitrarily. Edge weights to
    # vertices 0 and 1 are j and 2j in the 1-based gain notation.
    anchor,=[a for a,w in edges.items() if w==2]
    base=np.array(anchor)
    x=[np.zeros(8,dtype=np.int64),base]
    for j in range(3,27):
        options=[]
        for a,w in edges.items():
            if w!=j: continue
            for sign in (1,-1):
                b=(sign*np.array(a))%P
                if all(edges.get(canonical(b-u))==(i+1)*j%P for i,u in enumerate(x)):
                    options.append(b)
        only,=options
        x.append(only)
    scale=int(base[0])
    return np.array(x)*pow(scale,-1,P)%P,scale

def run(src):
    global START
    START=time.monotonic()
    with np.load(Path(src)/'traces.npz',allow_pickle=False) as data:
        u,v,D=data['u'],data['v'],data['D']
    m,h2=unmix(u,v,D)
    X,c=label(points(m))
    H=np.zeros(len(u),dtype=int)
    roots={i*i%P:i for i in range(1,255)}
    for k,a in enumerate(h2):
        if a:
            H[k]=roots[int(a)*c*c%P]
        else:
            # Rare frames with zero second moment: compare the whole folded trace.
            def hist(t):
                z=(X@t)%P
                i,j=np.triu_indices(26,1)
                r=(z[i]-z[j])%P
                b=np.bincount(np.minimum(r,P-r),weights=(i+1)*(j+1),minlength=255)
                b[0]*=2
                return b
            target=hist(u[k])-hist(v[k])
            for s in range(1,255):
                r=(np.arange(255)*s)%P
                if np.array_equal(target,D[k,np.minimum(r,P-r)]):
                    H[k]=s
                    break
    assert np.all(H>0)
    log('calibration complete')
    return X,H
