"""Recover all controls from the two public data files, with no generator input."""
import time,sys,json
from pathlib import Path
import numpy as np
from f61 import *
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
    for j in range(1,31):
        if j*j%P==int(v):return j
    raise ArithmeticError('nonresidue')
def unmix(u,v,D):
    r=np.arange(31,dtype=np.int64)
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
    B=residue((B+B.T)*31)
    j=np.flatnonzero(B.diagonal())[0]
    coeff=B[j]
    assert not residue(np.outer(coeff,coeff)-B[j,j]*B).any()
    qval=residue(q@coeff)
    good=qval!=0
    # qval is proportional to the true quadratic. Choose the square class of the row scale.
    inv=np.array([0]+[pow(k,-1,P) for k in range(1,P)])
    h2=(y[:,0].astype(np.int64)*inv[qval.astype(int)])%P
    c=1 if pow(int(h2[good][0]),30,P)==1 else 2
    h2=(h2*c)%P
    assert all(pow(int(t),30,P)==1 for t in h2[good])
    del A,w,q
    out={}
    missing=np.flatnonzero(~good)
    tests=[]
    take=np.flatnonzero(good)[:6800]
    norm=inv[h2[take]]
    log('paired moments, rank-one lift',int(sum(good)),'usable frames')
    for j,k in enumerate((2,4,6,8)):
        M=mons(k)
        # interpolate normalized homogeneous differential responses
        a=evaluate(u[take],M)
        vg=v[take]
        for start in range(0,len(a),512):
            a[start:start+512]-=evaluate(vg[start:start+512],M)
        vals=(y[take,j].astype(int)*(norm**(j+1)))%P
        beta=solve(a,vals).ravel().astype(int)
        tests.append(((evaluate(u[missing],M)-evaluate(v[missing],M))@beta).astype(int)%P)
        for t,b in zip(M,beta):
            out[t]=int(b)*pow(expand(t),-1,P)%P
        log('order',k,'coefficients',len(M))
        del a
    possible={i*i%P:i for i in range(1,31)}
    for z,k in enumerate(missing):
        candidates=[a for a in possible if all(t[z]*a**(j+1)%P==y[k,j] for j,t in enumerate(tests))]
        assert len(candidates)>0
        h2[k]=candidates[0] if len(candidates)==1 else 0
    return out,np.array([possible.get(x,0) for x in h2])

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
            L=power(residue(A+shift*I),30)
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


from math import comb
from itertools import combinations

@lru_cache(None)
def maps(a,b):
    ia={m:i for i,m in enumerate(mons(a))}
    ib={m:i for i,m in enumerate(mons(b))}
    pairs=[]
    for s in combinations(range(a+b),a):
        t=sorted(set(range(a+b))-set(s))
        pairs.append(([ia[tuple(m[j] for j in s)] for m in mons(a+b)],
                      [ib[tuple(m[j] for j in t)] for m in mons(a+b)]))
    return np.array(pairs).transpose(1,0,2)
def mul(u,v,a,b):
    # Product of homogeneous forms, represented in symmetric tensor convention
    i,j=maps(a,b)
    return (u[i]*v[j]).sum(0)*pow(len(i),-1,P)%P
def plate_moments(m,N):
    f=[None]+[np.array([m[t] for t in mons(2*j)]) for j in range(1,5)]
    M=[None]
    for j in range(1,5):
        r=f[j].copy()
        for k in range(1,j):
            r-=31*comb(2*j,2*k)*mul(M[k],M[j-k],2*k,2*(j-k))
        M.append((r*pow(N,-1,P))%P)
    return M

def factors(M,m,b,c):
    # Express latent normalized moments S2, S4, S6, S8 as linear
    # combinations of products of the plate moments. Tuple indices
    # specify products, e.g. (1,3) stands for M2*M6.
    s=[{}]
    for j in range(1,5):
        a=(4*m*(1+b**(2*j))-2*((1+b)**(2*j)+(1-b)**(2*j))+2*c**(2*j))%P
        if not a:return None
        d={(j,):1}
        for k in range(1,j):
            t=4*comb(2*j,2*k)*pow(b,2*(j-k),P)
            for r,x in s[k].items():
                for e,y in s[j-k].items():
                    f=tuple(sorted(r+e))
                    d[f]=d.get(f,0)-x*y*t
        s.append({r:x*pow(a,-1,P)%P for r,x in d.items()})
    return s
@lru_cache(None)
def flat(a,b):
    ix={x:i for i,x in enumerate(mons(a+b))}
    return np.array([[ix[tuple(sorted(u+v))] for u in mons(a)] for v in mons(b)])
def detect(mom,N):
    M=plate_moments(mom,N)
    products={(i,):M[i] for i in range(1,5)}
    for t in [(1,1),(1,2),(1,1,1),(1,3),(2,2),(1,1,2),(1,1,1,1)]:
        products[t]=mul(products[t[:-1]],M[t[-1]],2*sum(t[:-1]),2*t[-1])
    def form(s):return sum(v*products[t] for t,v in s.items())%P
    # Prefer the densest two-axis core. A full projective scan adds 122 paths.
    for m in range(int((1+(1+4*N)**.5)/4),7,-1):
        left=N-2*m*(2*m-1)
        if left<0 or left%122:continue
        tried=0
        ix=flat(4,4)
        # (1,b) and (1,1/b) exchange the two summation indices.
        for b in range(2,31):
            if min(pow(b,-1,P),P-pow(b,-1,P))<b:continue
            for c in range(1,31):
                s=factors(M,m,b,c)
                if not s:continue
                # A small overdetermined block is enough to reject a bad fit.
                T=form(s[4])
                B=T[ix[:m+6,:m+4]]
                tried+=1
                if len(reduce(B)[0])>m:continue
                S=[np.array([m])]+[form(r) for r in s[1:]]
                if len(reduce(S[4][ix])[0])!=m:continue
                mm={t:int(v) for j,arr in enumerate(S) for t,v in zip(mons(2*j),arr)}
                log('core hypothesis',m,b,c,'screened',tried,'additional pairs of lines',left//122)
                yield m,b,c,mm,left//122

def recover_core(m,mm):
    even=basis([0,2,4])
    H=np.array([[mm[tuple(sorted(a+b))] for b in even] for a in even])
    K=nullspace(H)
    assert len(K)==367-m
    columns=basis([0,2,4,6])
    A=prolong(K,even,basis([0,2]),columns)
    N=nullspace(A)
    assert len(N)==m
    js=reduce(N[:,:367])[0]
    assert len(js)==m
    rep=solve(N[:,js],N)
    index={a:j for j,a in enumerate(columns)}
    groups=[np.eye(len(N))]
    for t in mons(2):
        cols=[index[tuple(sorted(columns[j]+t))] for j in js]
        B=rep[:,cols]
        new=[]
        for W in groups:
            if len(W)==1:
                new.append(W)
                continue
            p,f,C=reduce(W)
            V=np.zeros_like(W)
            V[:,p]=np.eye(len(p))
            V[:,f]=C
            new.extend(residue(E@V) for E in separate(residue(V@B[:,p])))
        groups=new
        if len(groups)==m:break
    assert len(groups)==m
    y=residue(np.vstack(groups)@rep[:,:37]).astype(int)
    points=[]
    for row in y:
        w=pow(int(row[0]),-1,P)
        i=next(i for i in range(8) if row[index[(i,i)]])
        r=sqrtq(row[index[(i,i)]]*w%P)
        v=np.array([row[index[tuple(sorted((i,j)))]] for j in range(8)])
        points.append(canonical(v*w*pow(r,-1,P)))
    X=np.array(points)
    assert len(set(points))==m
    for k in (2,4,6,8):
        actual=evaluate(X,mons(k)).sum(0)%P
        assert np.array_equal(actual,[mm[t] for t in mons(k)])
    return X

def counts(z,rows):
    tab=np.empty((len(z),P),dtype=np.int64)
    A=rows.T.astype('f')
    for k in range(0,len(z),64):
        ids=(z[k:k+64].astype('f')@A).astype(np.int32)%P
        for j,r in enumerate(ids):
            tab[k+j]=np.bincount(r,minlength=P)
    return tab+tab[:,(-np.arange(P))%P]
def corr(H):
    y=np.fft.rfft(H)
    v=np.fft.irfft(y.real**2+y.imag**2,n=P)
    assert abs(v-v.round()).max()<.01
    return v.round().astype(np.int64)[:,:31]
def nonlinear_modes(L,coupons):
    """Identify a common feedback law on the six projective calibration samples."""
    a,b=np.triu_indices(len(L),1)
    excitations=np.vstack([L,L[a]+L[b],L[a]-L[b]])%P
    # Whiten with the inverse Gram matrix to make dot products independent of scale.
    gram=L.T@L%P
    inverse=solve(gram,np.eye(8)).astype(np.int64)
    C=np.asarray(coupons,dtype=np.int64).reshape(-1,3,8)
    def agree(X,y):
        q=np.flatnonzero(y)[0]
        return (X[:,q]!=0)&np.all((X*y[q]-X[:,q,None]*y)%P==0,axis=1)
    def canonical_rows(X):
        p=(X!=0).argmax(axis=1)
        inverse_table=np.array([0]+[pow(i,-1,61) for i in range(1,61)])
        return X*inverse_table[X[np.arange(len(X)),p],None]%P
    for metric in (np.eye(8,dtype=int),inverse):
        A=(excitations@metric@L.T)%P
        h=A.copy()
        bank={}
        matched=[[] for _ in range(3)]
        for k in range(1,12,2):
            V=(h@L)%P
            bank[k]=V
            for j in range(3):
                if agree(V,C[0,j]).any():
                    matched[j].append(k)
            h=h*(A*A%P)%P
        from itertools import product
        for orders in product(*matched):
            T=np.hstack([bank[k] for k in orders])
            if all(agree(T,y).any() for y in C.reshape(-1,24)):
                log('feedback orders',orders,'projective samples',len(C))
                return np.unique(canonical_rows(T),axis=0)
    raise ValueError('no common response model')

def lines(L,b,c,t,steps,U,V,D,coupons):
    i,j=np.where(~np.eye(len(L),dtype=bool))
    core=np.vstack([L[i]+b*L[j],L[i]-b*L[j],c*L])%P
    z=np.vstack((U,V))
    H=counts(z[:,:8],core)+2*t
    n=len(U)
    A=corr(H)
    r=np.arange(31)
    dest=steps[:,None]*r%P
    raw=D[np.arange(n)[:,None],np.minimum(dest,P-dest)]
    rem=raw-(A[:n]-A[n:])
    quiet=(steps>0)&~rem.any(1)
    log('undisturbed probe pairs',int(quiet.sum()))
    # A full pair of affine lines contributes uniformly unless z.d=0.
    # Enumerate physically consistent directions; all must avoid the quiet probes.
    ds=nonlinear_modes(L,coupons)
    for block in np.array_split(np.vstack([U[quiet],V[quiet]]),32):
        ds=ds[((block@ds.T)%P!=0).all(axis=0)]
    assert len(ds)==t,len(ds)
    hit=z@ds.T%P==0
    single=(hit[:n].sum(1)+hit[n:].sum(1)==1)&(steps>0)
    log('directions',len(ds),'isolated hits',int(single.sum()))
    # Evaluate the single-line correction for each possible folded offset.
    k=r[:,None]; rr=r[None,:]
    selfterm=P**2*(2*(rr==0).astype(int)+((rr-2*k)%P==0)+((rr+2*k)%P==0))-4*P
    total=int(H[0].sum())
    aff=[];ns=[]
    for a,d in enumerate(ds):
        ix=np.flatnonzero(np.r_[single,single]&hit[:,a])
        ns.append(len(ix))
        target=rem[ix%n]*np.where(ix<n,1,-1)[:,None]
        F=H[ix]
        pred=2*P*(F[:,(rr-k)%P]+F[:,(rr+k)%P])-4*total+selfterm
        ok=(pred==target[:,None,:]).all(2)
        assert np.all(ok.sum(1)==1)
        q=ok.argmax(1)
        # A last-bank offset of zero fixes a representative on this instance.
        # Fit the symmetric square on the first 16 coordinates, checking each equation.
        y=z[ix,:16]
        ai,aj=np.triu_indices(16)
        E=(y[:,ai]*y[:,aj])%P
        beta=solve(E,q*q%P).ravel().astype(int)
        B=np.zeros((16,16),int)
        for a1,a2,v in zip(ai,aj,beta):
            B[a1,a2]=B[a2,a1]=v*(1 if a1==a2 else 31)%P
        s=np.flatnonzero(B.diagonal())[0]
        offset=B[s]*pow(sqrtq(B[s,s]),-1,P)%P
        assert not ((np.outer(offset,offset)-B)%P).any()
        offset=np.r_[offset,np.zeros(8,dtype=int)]
        aff.append((offset+np.arange(P)[:,None]*d)%P)
    log('isolated probes per line pair',min(ns),max(ns))
    R=np.vstack([np.pad(core,((0,0),(0,16)))]+aff)
    miss=steps==0
    if miss.any():
        E=corr(counts(np.vstack([U[miss],V[miss]]),R))
        t=miss.sum()
        pred=E[:t]-E[t:]
        for k,o in zip(np.flatnonzero(miss),pred):
            for h in range(1,31):
                j=h*r%P
                if np.array_equal(o,D[k,np.minimum(j,P-j)]):
                    steps[k]=h;break
    assert np.all(steps)
    return R,steps

def run(src):
    global START
    START=time.monotonic()
    with np.load(Path(src)/'plate.npz',allow_pickle=False) as a:
        u,v,D=a['u'],a['v'],a['D']
    N=json.loads((Path(src)/'plate.json').read_text())['paths']
    u=u.astype(np.int64);v=v.astype(np.int64)
    coupons=json.loads((Path(src)/"plate.json").read_text())["coupons"]
    mom,steps=unmix(u[:,:8],v[:,:8],D)
    log("steps requiring exact integer comparison",int((steps==0).sum()))
    for m,b,c,mm,t in detect(mom,N):
        try:
            L=recover_core(m,mm)
            return lines(L,b,c,t,steps.copy(),u,v,D,coupons)
        except (AssertionError,ValueError,ArithmeticError):
            log('discarded inconsistent fit')
    raise RuntimeError('no consistent structure found')
