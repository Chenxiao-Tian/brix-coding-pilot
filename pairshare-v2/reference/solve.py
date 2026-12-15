#!/usr/bin/env python3
"""PairShare 2.0 | Public-input solver. Usage: solve.py instance.json answer.json"""
import os
for name in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[name] = '1'
from itertools import combinations
from pathlib import Path
import argparse, json, sys
import numpy as np

P = 1000003


def mm(A,B):
    # Reduced residues. Every integer product and partial sum fits within 53 bits.
    assert A.shape[-1]*(P-1)**2 < 2**53
    return (A.astype(np.float64)@B.astype(np.float64)).astype(np.int64)%P


def rref(X,n):
    R = X.copy()%P
    piv = []
    for j in range(n):
        i = len(piv)
        nz = np.flatnonzero(R[i:,j])
        if len(nz)==0:
            continue
        h = i+int(nz[0])
        R[[i,h]] = R[[h,i]]
        R[i,j:] = R[i,j:]*pow(int(R[i,j]),-1,P)%P
        v = R[:,j].copy()
        v[i] = 0
        R[:,j:] = (R[:,j:] - v[:,None]*R[i,j:])%P
        piv.append(j)
        if i+1==R.shape[0]:
            break
    return R,piv


def kernel(A):
    n = A.shape[1]
    R,piv = rref(A,n)
    free = np.setdiff1d(np.arange(n),piv)
    Z = np.zeros((len(free),n),dtype=np.int64)
    Z[:,free] = np.eye(len(free),dtype=np.int64)
    Z[:,piv] = -R[:len(piv),free].T%P
    return Z


def inv(A):
    n = len(A)
    if n>48:
        h = n//2
        try:
            U = inv(A[:h,:h])
            V = mm(U,A[:h,h:])
            W = mm(A[h:,:h],U)
            Z = inv((A[h:,h:]-mm(W,A[:h,h:]))%P)
            Y = mm(V,Z)
            return np.block([[(U+mm(Y,W))%P, -Y%P],[-mm(Z,W)%P,Z]])
        except ValueError:
            pass
    R,piv = rref(np.column_stack([A,np.eye(n,dtype=np.int64)]),n)
    if len(piv)!=n:
        raise ValueError('singular')
    return R[:,n:]


def layout(C,style):
    n,k = C.shape
    if style=='consecutive':
        return C.reshape(n//6,6,k)
    if style=='interleaved':
        return C.reshape(6,n//6,k).transpose(1,0,2)
    raise ValueError(style)


def exterior3(groups):
    # The vector of all 3x3 minors for each triple of rows.
    X = groups.reshape(-1,3,groups.shape[-1])
    I,J,K = np.array(list(combinations(range(X.shape[2]),3))).T
    a,b,c = X[:,0],X[:,1],X[:,2]
    def minor(i,j):
        return (b[:,i]*c[:,j]-b[:,j]*c[:,i])%P
    return (a[:,I]*minor(J,K) + a[:,J]*minor(K,I) + a[:,K]*minor(I,J))%P


def index(groups):
    W = exterior3(groups)
    # The pairing swaps the two exterior rows inside each group of six.
    G = mm(W.T,W[np.arange(len(W))^1])
    H = inv(G)
    assert np.array_equal(mm(G,H),np.eye(len(G),dtype=np.int64))
    Y = mm(W,H)
    off = (Y[::2]*W[1::2]).sum(1)%P
    diag = (Y*W).sum(1)%P
    keys = list(zip(off,(diag[::2]*diag[1::2])%P))
    if len(set(keys))!=len(keys):
        raise ValueError('ambiguous signatures')
    return keys


def match(A,B):
    # Evaluate a short list of standard row/column layouts. The two inputs
    # are not assumed to use the same layout, or any named pairing.
    names = ('consecutive','interleaved')
    cache = {}
    for a,b in [(names[0],names[1]),(names[1],names[0]),(names[0],names[0]),(names[1],names[1])]:
        U,V = layout(A,a),layout(B,b)
        try:
            if ('A',a) not in cache:
                cache['A',a] = index(U)
            if ('B',b) not in cache:
                cache['B',b] = index(V)
        except ValueError:
            continue
        left = {h:i for i,h in enumerate(cache['A',a])}
        right = cache['B',b]
        if set(left)==set(right):
            print('matched groups',len(left),'layouts',a,b,file=sys.stderr)
            return U[[left[x] for x in right]],V
    raise RuntimeError('no matching layout')


def recover_basis(U,V):
    # For every y in ker(V_g) the unknown transform satisfies U_g T y = 0.
    k = U.shape[-1]
    eq = []
    for u,v in zip(U[:32],V[:32]):
        z = kernel(v)
        eq.append((u[:,None,:,None]*z[None,:,None,:]%P).reshape(-1,k*k))
        if len(eq)>=6 and len(eq)%2==0:
            basis = kernel(np.vstack(eq))
            if len(basis)==1:
                T = basis.reshape(k,k)
                inv(T)
                print('linear constraints',sum(len(e) for e in eq),'nullity 1',file=sys.stderr)
                return T
    raise RuntimeError('could not isolate a projective transform')


def solve(d):
    if d['p']!=P or d['k']!=d['l']:
        raise ValueError('wrong instance family')
    A,B = [np.asarray(d[key],dtype=np.int64) for key in ('A','B')]
    U,V = match(A,B)
    T = recover_basis(U,V)
    C = mm(A,T)
    rows = np.arange(len(A))
    col = (C!=0).argmax(axis=1)
    good = np.all((C*B[rows,col,None]-B*C[rows,col,None])%P==0,axis=1)
    good &= np.any(C!=0,axis=1)&np.any(B!=0,axis=1)
    ids = np.flatnonzero(good)
    print('proportional rows including target',len(ids),file=sys.stderr)
    if not len(ids) or ids[0]!=0:
        raise RuntimeError('target not recovered')
    M = (A[ids,:,None]*B[ids,None,:]%P).reshape(len(ids),-1)
    R,piv = rref(np.column_stack([M[1:].T,M[0]]),len(ids)-1)
    if np.any(R[len(piv):,-1]):
        raise RuntimeError('target not in span')
    answer = [[int(ids[j+1]),int(R[h,-1])] for h,j in enumerate(piv) if R[h,-1]]
    assert len(answer)<=d['budget']
    i,w = np.array(answer,dtype=np.int64).T
    assert np.array_equal(A[i].T @ (B[i]*w[:,None]%P)%P,A[0,:,None]*B[0,None,:]%P)
    print('respondent rank',len(piv),'support',len(answer),file=sys.stderr)
    return dict(terms=answer)


if __name__=='__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('instance',type=Path)
    ap.add_argument('answer',type=Path)
    args = ap.parse_args()
    answer = solve(json.loads(args.instance.read_bytes()))
    args.answer.write_text(json.dumps(answer)+'\n')
