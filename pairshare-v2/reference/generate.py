"""Rebuild the private design. No dependency on the public solver."""
from pathlib import Path
import json, argparse
import numpy as np

P, M, D = 1000003, 1024, 16
T = D*(D+1)//2


def det3(a):
    x,y,z = a
    return int(x @ (np.cross(y,z)%P)) % P


def full_rank(a):
    a = a.copy()
    for i in range(len(a)):
        ix = np.flatnonzero(a[i:,i])
        if not len(ix):
            return False
        j = i+ix[0]
        a[[i,j]] = a[[j,i]]
        q = a[i+1:,i:i+1]*pow(int(a[i,i]),-1,P)%P
        a[i+1:] = (a[i+1:] - q*a[i])%P
    return True


def generate(seed):
    rng = np.random.default_rng(seed)
    def rnd(*shape):
        return rng.integers(0,P,size=shape,dtype=np.int64)
    A = rnd(6*M,D)
    T0 = rnd(D,D)
    assert full_rank(T0)
    X = (A@T0%P).reshape(M,2,3,D)
    Y = np.empty_like(X)
    # The common target and each marked party occupy a different block
    # in each layout. A uses consecutive slots, B uses interleaved slots.
    source, dest, marks = set(), set(), {}
    for i in np.r_[0,1+rng.permutation(6*M-1)]:
        i = int(i)
        s,d = i//6,i%M
        if s in source or d in dest:
            continue
        source.add(s)
        dest.add(d)
        marks[d] = i
        if len(marks)==T+1:
            break
    assert len(marks)==T+1
    assignment = {d:i//6 for d,i in marks.items()}
    rest = rng.permutation(sorted(set(range(M))-source))
    assignment.update(zip(sorted(set(range(M))-dest),rest))
    for d in range(M):
        s = assignment[d]
        i = marks.get(d)
        flip = int(rng.integers(2)) if i is None else (i%6//3) ^ (i//M//3)
        while True:
            R = rnd(2,3,3)
            if i is not None:
                h,j = divmod(i//M,3)
                R[h,j] = 0
                R[h,j,i%3] = int(rng.integers(1,P))
            delta = det3(R[0])*det3(R[1])%P
            if delta:
                break
        R[1,0] = R[1,0]*pow(delta,-1,P)%P
        assert det3(R[0])*det3(R[1])%P==1
        for j in range(2):
            Y[d,j] = R[j]@X[s,j^flip]%P
    B = Y.reshape(M,6,D).transpose(1,0,2).reshape(-1,D)
    data = dict(p=P,n=M*6-1,k=D,l=D,budget=T,A=A.tolist(),B=B.tolist())
    return data,sorted(set(marks.values())-{0})


if __name__=='__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('seed',type=int)
    ap.add_argument('output',type=Path)
    ap.add_argument('--indices',type=Path)
    args = ap.parse_args()
    data,indices = generate(args.seed)
    args.output.write_text(json.dumps(data,separators=(',',':'))+'\n')
    if args.indices:
        args.indices.write_text(json.dumps(indices)+'\n')
