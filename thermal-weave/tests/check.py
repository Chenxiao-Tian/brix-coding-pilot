"""Read data only. No submitted code or hidden answers are imported."""
from pathlib import Path
from decimal import Decimal as D, localcontext
import json, math, sys
import numpy as np
import grade_tree, dynamic_check
from grade_tree import Reject

DATA=Path(__file__).resolve().parent/'data'
def need(cond,reason):
    if not cond:raise Reject(reason)
def keys(r,k):
    need(type(r) is dict and set(r)==set(k.split()),'expected fields '+k)
def unique(pairs):
    r={}
    for k,v in pairs:
        need(k not in r,'duplicate JSON key')
        r[k]=v
    return r
def real(token):
    v=float(token)
    need(math.isfinite(v) and (v!=0. or D(token).is_zero()),'nonfinite or underflowed number')
    return v
def read(path):
    need(path.is_file() and not path.is_symlink(),'missing or invalid result.json')
    need(path.stat().st_size<=2**21,'file too large')
    try:return json.loads(path.read_text('utf-8'),object_pairs_hook=unique,parse_float=real,parse_constant=real)
    except (ValueError,RecursionError,ArithmeticError,UnicodeError) as e:raise Reject('invalid JSON') from e

def integer(x,lo,hi,name):
    need(type(x) is int and lo<=x<=hi,name+' integer range')
    return x
def array(a,shape,name,limits=None):
    def walk(v,s):
        if not s:
            if limits:return integer(v,*limits,name)
            need(type(v) in (int,float) and -1e40<v<1e40,name+' invalid number')
            return v
        need(type(v) is list and len(v)==s[0],name+' shape')
        return [walk(w,s[1:]) for w in v]
    return np.array(walk(a,shape))

def assemble(H,V):
    n=len(H);idx=np.arange(n*n).reshape(n,n)
    nodes=np.r_[idx[0],idx[:,-1],idx[-1,::-1],idx[::-1,0]]
    legs=np.r_[V[0],H[:,-1],V[-1,::-1],H[::-1,0]]
    K=np.zeros((n*n,n*n),np.int64)
    for i,j,w in ((idx[:,1:],idx[:,:-1],H[:,1:-1]),(idx[1:,:],idx[:-1,:],V[1:-1])):
        K[i,j]=K[j,i]=-w
    np.fill_diagonal(K,-K.sum(axis=1))
    np.add.at(K,(nodes,nodes),legs)
    return K,nodes,legs

def response(K,nodes,legs,n):
    # Banded LDL elimination of all internal nodes with 96 simultaneous port loads.
    m=len(K);p=len(legs)
    a=[[D(int(x)) for x in row[i:i+n+1]] for i,row in enumerate(K)]
    for row in a:row[0]+=D('0.03')
    u=[[D(0)]*p for _ in range(m)]
    for j,i in enumerate(nodes):u[i][j]=D(int(legs[j]))
    for i,row in enumerate(a):
        for k in range(1,len(row)):
            if not row[k]:continue
            f=row[k]/row[0]
            r=a[i+k]
            for j,t in enumerate(row[k:]):r[j]-=f*t
            u[i+k]=[x-f*y for x,y in zip(u[i+k],u[i])]
    for i in reversed(range(m)):
        for k,g in enumerate(a[i][1:],1):
            if g:u[i]=[x-g*y for x,y in zip(u[i],u[i+k])]
        u[i]=[x/a[i][0] for x in u[i]]
    return [[int(legs[i])*(int(i==j)-v) for j,v in enumerate(u[a0])] for i,a0 in enumerate(nodes)]

def survey(cfg,r):
    n=cfg['n'];m=4*n
    h=array(r['horizontal'],(n,n+1),'horizontal',(2,31))
    v=array(r['vertical'],(n+1,n),'vertical',(2,31))
    perm=array(r['port'],(m,),'port',(0,m-1)).tolist()
    need(sorted(perm)==list(range(m)),'port must be a permutation')
    need([perm[i] for i in cfg['ports_1_2']]==[1,2],'wiring anchors')
    g=array(r['gain'],(m,),'gain',(750,1250)).tolist()
    need(g[0]==1000,'reference gain')
    nu=integer(r['noise'],100,900,'noise')
    K,nodes,legs=assemble(h,v)
    need(all(legs[i-1]<legs[i] for i in range(0,m,n)),'corner leg order')
    import verify_extra
    try:C=verify_extra.check(DATA,r['electronics'])
    except ValueError as exc:raise Reject('electronics: '+str(exc)) from exc
    with localcontext() as ctx:
        ctx.prec=100
        B=response(K,nodes,legs,n)
        # First hold the bath at zero. Its common-mode port response is B @ 1.
        a=[sum(B[i]) for i in perm]
        measured=list(map(D,(DATA/'bath.txt').read_text().split()))
        means=[sum(q*k*x for q,k,x in zip(row,g,a))/10000000 for row in r['electronics']]
        bath=max(abs(x-y) for x,y in zip(measured,means))
        need(bath<=D('1e-70'),'bath discrepancy %.6e exceeds 1e-70'%bath)
        # The floating temperature cancels net flux. Eliminate this one scalar.
        total=sum(a)
        L=[[B[i][j]-a[u]*a[v]/total for v,j in enumerate(perm)] for u,i in enumerate(perm)]
        W=[[x*k for x,k in zip(row,cfg['variance_code'])] for row in L]
        e=D(0)
        for i,line in enumerate(C):
            for j in range(i,m):
                s=line[j]
                y=sum(a*b for a,b in zip(W[i],L[j]))/100
                if i==j:y+=D(nu)/1000
                e=max(e,abs(D(s)-g[i]*g[j]*y/1000000))
        need(e<=D('1e-70'),'covariance discrepancy %.6e exceeds 1e-70'%e)
    return h,v,K+cfg['ground']*np.eye(n*n),float(e),float(bath)

def cycle(cfg,H,V,choice,obj):
    keys(obj,'ends sensor peak gh gv')
    p=obj['peak']
    need(type(p) is list and len(p)==3,'peak shape')
    integer(p[0],1,40,'peak tick');integer(p[1],0,575,'peak node')
    specs={'ends':(4,576),'peak':(3,),'sensor':(),'gh':(24,25),'gv':(25,24)}
    proposed={k:array(obj[k],shape,k) for k,shape in specs.items()}
    ref=dynamic_check.solve(cfg,H,V,choice)
    need(p[:2]==ref['peak'][:2],'peak index mismatch')
    errors={}
    for k,a in proposed.items():
        error=float(np.max(np.abs(a-np.asarray(ref[k]))))
        need(error<=(1e-11 if k in ('gh','gv') else 1e-9),k+' discrepancy %.6e'%error)
        errors[k]=error
    return dict(peak=ref['peak'],sensor=ref['sensor'],errors=errors)
def verify(r):
    keys(r,'electronics horizontal vertical port gain noise design cycle')
    cfg=json.loads((DATA/'plate.json').read_text())
    H,V,K,error,bath=survey(cfg,r)
    proof=grade_tree.grade(K,np.array(cfg['loads']).T,cfg['sites'],cfg['link'],r['design'])
    periodic=cycle(cfg,H,V,r['design']['choice'],r['cycle'])
    return dict(bath_max=bath,covariance_max=error,proof=proof,periodic=periodic)
if __name__=='__main__':
    try:
        need(len(sys.argv)==2,'usage: check.py result.json')
        print(json.dumps(dict(reward=1,**verify(read(Path(sys.argv[1])))),indent=2,allow_nan=False))
    except Reject as exc:
        print(json.dumps(dict(reward=0,reason=str(exc))));sys.exit(1)
