#!/usr/bin/env python3
"""Exact evaluation of the stated matrix identity. Python 3.10+, stdlib."""
import json
import sys


def weights(obj,n,p):
    if isinstance(obj,dict):
        x = obj.get('terms')
    elif isinstance(obj,list) and len(obj)==n and all(type(v) is int for v in obj):
        x = [[i,v] for i,v in enumerate(obj,1)]
    else:
        x = obj
    if not isinstance(x,list):
        raise ValueError('expected list of pairs or a dense vector')
    w = {}
    for row in x:
        if not isinstance(row,list) or len(row)!=2 or any(type(v) is not int for v in row):
            raise ValueError('term must be a pair of integers')
        i,v = row
        if not 1<=i<=n:
            raise ValueError('party index outside 1..n')
        w[i] = (w.get(i,0)+v)%p
    return {i:v for i,v in w.items() if v}


def check(d,answer):
    p,n,k,l,bound = (d[x] for x in ('p','n','k','l','budget'))
    A,B = d['A'], d['B']
    w = weights(answer,n,p)
    residual = [[-a*b for b in B[0]] for a in A[0]]
    for i,v in w.items():
        for r,a in enumerate(A[i]):
            row = residual[r]
            f = v*a%p
            for c,b in enumerate(B[i]):
                row[c] += f*b
    bad = [(r,c,residual[r][c]%p) for r in range(k) for c in range(l)
           if residual[r][c]%p]
    return dict(ok=len(w)<=bound and not bad, support=len(w), budget=bound,
                mismatches=len(bad), first_mismatch=bad[0] if bad else None)


def main():
    if len(sys.argv)!=3:
        sys.exit('usage: python3 check.py instance.json answer.json')
    if hasattr(sys,'set_int_max_str_digits'):
        sys.set_int_max_str_digits(0)
    with open(sys.argv[1],encoding='utf-8') as f:
        d = json.load(f)
    try:
        with open(sys.argv[2],encoding='utf-8') as f:
            ans = json.load(f)
        result = check(d,ans)
    except (OSError,ValueError,RecursionError) as e:
        result = dict(ok=False,error=str(e))
    print(json.dumps(result,sort_keys=True))
    return 0 if result['ok'] else 1


if __name__=='__main__':
    sys.exit(main())
