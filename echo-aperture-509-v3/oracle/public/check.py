#!/usr/bin/env python3
"""Public verifier for Echo Aperture 509. Requires Python 3.10+ and NumPy."""
import json
import sys
from pathlib import Path
import numpy as np
from plate import check as platecheck
from shape import check as certify

ROOT=Path(__file__).resolve().parent
P=509
G=np.arange(1,27,dtype=np.int64)
I,J=np.triu_indices(26,1)
W=G[I]*G[J]

def unique(items):
    d=dict(items)
    if len(items)!=len(d): raise ValueError("duplicate JSON key")
    return d

def reject(_):
    raise ValueError("nonfinite number")

def parse(path):
    with open(path,'rb') as f:
        raw=f.read(8388609)
    if len(raw)>8388608: raise ValueError('answer exceeds 8388608 bytes')
    a=json.loads(raw.decode('utf-8'),object_pairs_hook=unique,parse_constant=reject)
    if type(a)!=dict or set(a)!={'X','strides','plate','steps','design'}:
        raise ValueError('expected exactly X, strides, plate, steps, design')
    return a

def ints(x,n,lo,hi,tag):
    if type(x)!=list or len(x)!=n or any(type(v)!=int or v<lo or v>hi for v in x):
        raise ValueError(f'{tag} must contain {n} integers in [{lo},{hi}]')
    return x

def simulate(T,X,h):
    # Combine each pair with its reverse. At zero lag both orders contribute.
    result=np.empty((len(T),255),np.int64)
    for j in range(0,len(T),256):
        d=(T[j:j+256]@X.T)*h[j:j+256,None]%P
        r=(d[:,I]-d[:,J])%P
        b=np.minimum(r,P-r)+np.arange(len(d))[:,None]*255
        y=np.bincount(b.ravel(),np.broadcast_to(W,b.shape).ravel(),minlength=len(d)*255)
        result[j:j+len(d)]=y.reshape(-1,255)
    result[:,0]*=2
    return result

def grade(a):
    info=json.loads((ROOT/'input.json').read_text())
    n=info['frames']
    if type(a['X'])!=list or len(a['X'])!=26: raise ValueError('expected 26 rows in X')
    x=np.array([ints(r,8,0,508,'row of X') for r in a['X']],dtype=np.int64)
    if x[0].any() or x[1,0]!=1 or len(set(map(tuple,x)))<26:
        raise ValueError('incorrect anchors or repeated response row')
    h=np.array(ints(a['strides'],n,1,254,'strides'),dtype=np.int64)
    with np.load(ROOT/'traces.npz',allow_pickle=False) as data:
        delta=simulate(data['u'],x,h)-simulate(data['v'],x,h)-data['D']
    hit=int(np.sum(~np.any(delta,axis=1)))
    out={'frames_matched':hit,'frames':n,'different_bins':int(np.count_nonzero(delta)),
         'max_error':int(np.max(np.abs(delta))),'score':0}
    if hit!=n:
        out['reason']='power difference mismatch'
        return out
    try:
        out.update(platecheck(ROOT,a['plate'],a['steps']))
        if out['plate_frames_matched']!=out['plate_frames']:
            out['reason']='plate response mismatch'
            return out
        gates=json.loads((ROOT/'plate.json').read_text())['gates']
        out['certificate']=certify(x,info['states'],a['design'],a['plate'],gates)
    except (ValueError,TypeError,OverflowError) as exc:
        out['reason']=str(exc)
        return out
    out['score']=int(out['certificate']['passed'])
    if not out['score']:out['reason']='invalid optimality gap'
    return out

def main():
    if len(sys.argv)!=2:
        print('usage: python3 public/check.py answer.json',file=sys.stderr)
        return 2
    try: a=parse(sys.argv[1])
    except (ValueError,OSError,RecursionError) as exc: out={'score':0,'reason':str(exc)}
    else:
        try: out=grade(a)
        except (ValueError,TypeError,OverflowError) as exc: out={'score':0,'reason':str(exc)}
    print(json.dumps(out,allow_nan=False))
    return 1-out['score']
if __name__=='__main__': sys.exit(main())
