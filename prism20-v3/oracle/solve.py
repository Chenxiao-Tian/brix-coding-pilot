"""Public-input-only oracle. Python 3.10+ and one C++17 helper."""
import itertools, json, math, random, subprocess, sys, tempfile
from pathlib import Path
from collections import Counter

N=1<<20
pairs=list(itertools.combinations(range(20),2))

def bits(x):
    while x:
        b=x&-x
        yield b.bit_length()-1
        x^=b

def linear(A,x):
    y=0
    for i in bits(x): y^=A[i]
    return y

def echelon(vs):
    pivot={}
    for v in vs:
        while v:
            j=v.bit_length()-1
            if j in pivot: v^=pivot[j]
            else:
                pivot[j]=v
                break
    return pivot

def null(P,n):
    basis=[]
    for j in range(n):
        if j not in P:
            v=1<<j
            for i,r in sorted(P.items()):
                if (v&r).bit_count()%2: v|=1<<i
            basis.append(v)
    return basis

def wedge(a,b):
    return sum(((((a>>i)&(b>>j))^((a>>j)&(b>>i)))&1)<<r
               for r,(i,j) in enumerate(pairs))

def isotropic_count(triple):
    # Off-diagonal distances on the cyclically indexed 20-bit word.
    def rot(x,j): return ((x<<j)|(x>>(20-j)))&(N-1)
    def ok(d):
        return all(not ((x & (rot(y,d)^rot(y,20-d))).bit_count()&1)
                   for x,y in itertools.combinations(triple,2))
    return sum(ok(d) for d in range(1,10))

def consensus(triples):
    scored=[(isotropic_count(t),t) for t in triples]
    hist=Counter(i for i,t in scored)
    print('cyclic isotropy histogram:',dict(sorted(hist.items())),file=sys.stderr)
    rng=random.Random(0)
    for cutoff in range(9,-1,-1):
        chosen=[t for s,t in scored if s>=cutoff]
        if len(chosen)<60: continue
        groups=[[wedge(a,b) for a,b in itertools.combinations(t,2)] for t in chosen]
        take=min(67,len(groups))
        for trial in range(2000):
            E=echelon(itertools.chain.from_iterable(rng.sample(groups,take)))
            if len(E)!=180: continue
            K=null(E,190)
            agree=sum(all(not ((w&f).bit_count()&1) for w in g for f in K) for g in groups)
            if agree>=max(take,math.ceil(len(groups)*0.7)):
                print(f'isotropy >= {cutoff}: {agree}/{len(groups)} common, rank {len(E)}, trial {trial+1}',file=sys.stderr)
                return K
    raise ValueError('no pencil found')

def matrix(form):
    M=[0]*20
    for r in bits(form):
        i,j=pairs[r]
        M[i]|=1<<j
        M[j]|=1<<i
    return M

def inverse(A):
    cols=[a|(1<<(20+j)) for j,a in enumerate(A)]
    for i in range(20):
        p=next(j for j in range(i,20) if cols[j]>>i&1)
        cols[i],cols[p]=cols[p],cols[i]
        for j in range(20):
            if j!=i and cols[j]>>i&1: cols[j]^=cols[i]
    return [a>>20 for a in cols]

def orbit(M,x):
    out=[x]
    while len(out)<=1023:
        x=linear(M,x)
        if x==out[0]: return out
        out.append(x)
    return []

def get_scalar(K):
    J=inverse(matrix(K[0]))
    for i in range(2,1024):
        A=[linear(J,a) for a in matrix(linear(K,i))]
        if len(orbit(A,1))==1023: return A
    raise ValueError('no order-1023 scalar')

def color(h,seq):
    b=2
    for x in seq:
        if h[x]!=2:
            if b==2: b=h[x]
            if h[x]!=b: return -1
    return b

def axes(h,A):
    good=[]
    owner=bytearray(N)
    valid=bytearray(N)
    for a in range(1,N):
        if owner[a]: continue
        seq=orbit(A,a)
        assert len(seq)==1023
        for v in seq: owner[v]=1
        if color(h,seq) in (0,1):
            good.append(a)
            for v in seq: valid[v]=1
    print('compatible scalar orbits:',len(good),file=sys.stderr)
    assert len(good)==343
    # Test for a full coset of the cube subgroup between two compatible axes.
    for x in good:
        X=orbit(A,x)
        for y in good:
            if y<=x: continue
            for r in range(3):
                if all(valid[X[i]^y] for i in range(r,1023,3)):
                    return X,orbit(A,y)
    raise ValueError('no axis pair')

def recover(h,X,Y):
    out=[[color(h,U)]+U[:10] for U in (X,Y)]
    counts=[]
    for k in range(10):
        count=0
        offsets=[(i<<k)%1023 for i in range(1023)]
        for j in range(1023):
            seq=(X[i]^Y[(off+j)%1023] for i,off in enumerate(offsets))
            c=color(h,seq)
            if c in (0,1):
                out.append([c]+[X[i]^Y[(offsets[i]+j)%1023] for i in range(10)])
                count+=1
        counts.append(count)
    print('compatible graph counts:',counts,file=sys.stderr)
    assert len(out)==1025
    return out

def solve(src,helper):
    raw=subprocess.check_output([str(Path(helper).resolve()),str(src)])
    triples=[tuple(map(int,row.split())) for row in raw.splitlines()]
    print('observed 3-spaces:',len(triples),file=sys.stderr)
    h=Path(src).read_bytes()
    K=consensus(triples)
    A=get_scalar(K)
    return recover(h,*axes(h,A))

if __name__=='__main__':
    if len(sys.argv) not in (3,4):
        sys.exit('usage: python3 solve.py partial.bin answer.json [compiled-helper]')
    with tempfile.TemporaryDirectory() as td:
        if len(sys.argv)==4: exe=sys.argv[3]
        else:
            exe=str(Path(td)/'planes')
            subprocess.run(['g++','-O3','-std=c++17',str(Path(__file__).with_name('planes.cpp')),'-o',exe],check=True)
        answer=solve(sys.argv[1],exe)
        Path(sys.argv[2]).write_text(json.dumps(answer,separators=(',',':'))+'\n')
