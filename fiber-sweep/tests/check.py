"""Offline output-only checker. No private reference values or imports from submissions."""
from pathlib import Path
import json,sys,math
from decimal import Decimal, InvalidOperation
import numpy as np
from optics_grade import grade

DATA=Path(__file__).resolve().parent/'data'
KEYS=set('axes zero receiver source gain dark rho bad trim faults dgd filters best_delay'.split())

class Reject(Exception):
    pass

def require(test,reason):
    if not test:raise Reject(reason)

def fields(d,expected):
    require(type(d) is dict and set(d)==expected,'wrong JSON keys')

def number(x,low,high,label):
    require(type(x) in (int,float) and low<=x<=high and math.isfinite(x),label+' numeric range')
    return x

def integer(x,a,b,label):
    require(type(x) is int and a<=x<=b,label+' integer range')
    return x

def seq(x,n,name):
    require(type(x) is list and len(x)==n,name+' length')
    return x

def array(x,shape,name,limit):
    def walk(y,d):
        if not d:return number(y,-limit,limit,name)
        return [walk(v,d[1:]) for v in seq(y,d[0],name)]
    return np.asarray(walk(x,shape),float)

def unique(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,'duplicate JSON key')
        d[k]=v
    return d

def decimal(token):
    val=float(token)
    require(math.isfinite(val) and (val!=0. or Decimal(token).is_zero()),'nonfinite or underflowed number')
    return val

def read_result(path):
    require(path.is_file() and not path.is_symlink(),'missing or invalid result.json')
    require(path.stat().st_size<=2097152,'file exceeds 2 MiB')
    try:
        r=json.loads(path.read_text('utf-8'),object_pairs_hook=unique,parse_float=decimal,parse_constant=decimal)
    except (UnicodeError, ValueError, ArithmeticError, RecursionError, InvalidOperation) as ex:
        raise Reject('invalid JSON') from ex
    fields(r,KEYS)
    return r

def fixture(obj,name):
    M=array(obj,(3,3),name,2)
    require(np.max(abs(M.T@M-np.eye(3)))<=2.e-7 and abs(np.linalg.det(M)-1)<=2.e-7,name+' must be a proper rotation')
    return M

def calibration(r,cfg):
    for row in seq(r['axes'],cfg['sections'],'axes'):
        t,p=seq(row,2,'axis')
        integer(t,15,164,'polar');integer(p,0,359,'azimuth')
    require(all([t,p]==r['axes'][j] for j,t,p in cfg['anchors']),'axis anchor mismatch')
    zero=integer(r['zero'],0,4095,'zero')
    A=fixture(r['receiver'],'receiver');B=fixture(r['source'],'source')
    gain=array(r['gain'],(7,),'gain',2)
    dark=array(r['dark'],(7,),'dark',2)
    require(gain[0]-np.linalg.norm(gain[1:].reshape(3,2),axis=1).sum()>=.2,'gain floor')
    rho=number(r['rho'],.1,.6,'rho')
    with np.load(DATA/'sweep.npz',allow_pickle=False) as f:
        x,a,b,y=(f[name] for name in ('x','analyzer','launch','log'))
    bad=np.array([integer(i,0,len(x)-1,'bad index') for i in seq(r['bad'],cfg['n_bad'],'bad')])
    require(np.all(np.diff(bad)>0),'bad must be strictly increasing')
    keep=np.ones(len(x),bool);keep[bad]=False
    # Explicit Rodrigues propagation, independent of the solver's harmonic representation.
    arg=x+2*np.pi*zero/4096.
    c,s=np.cos(arg)[:,None],np.sin(arg)[:,None]
    v=b@B
    for t,p in np.deg2rad(r['axes']):
        n=np.array([np.sin(t)*np.cos(p),np.sin(t)*np.sin(p),np.cos(t)])
        v=v*c+np.cross(n,v)*s+(v@n)[:,None]*n*(1-c)
    intensity=np.sum((a@A)*v,axis=1)**2
    def response(coef):
        return coef[0]+sum(coef[2*j-1]*np.cos(j*x)+coef[2*j]*np.sin(j*x) for j in (1,2,3))
    raw=response(dark)+intensity*response(gain)
    clean=np.empty(len(y));prev=cfg['initial']
    for i,p in enumerate(raw):
        prev=rho*prev+(1-rho)*p
        clean[i]=prev
    error=np.abs(clean-y)
    peak=float(error[keep].max()); floor=float(error[bad].min())
    require(peak<=2.e-6,'clean sweep maximum residual %.9g exceeds 2e-6'%peak)
    require(floor>=.04,'rejected sample residual below 0.04')
    return dict(clean_max=peak,bad_min=floor,bad_count=len(bad))

def controller(r,cfg):
    data=json.loads((DATA/'controller.json').read_text())
    p=data['modulus']
    table=[[integer(v,0,p-1,'trim') for v in seq(row,cfg['sections'],'trim row')]
           for row in seq(r['trim'],len(cfg['phases']),'trim')]
    h=sum(table,[])
    words=data['words']
    faulty=[integer(i,0,len(words)-1,'fault index') for i in seq(r['faults'],data['faults'],'faults')]
    require(all(i<j for i,j in zip(faulty,faulty[1:])),'faults must be strictly increasing')
    mismatch=[]
    for r0,(row,value) in enumerate(zip(data['matrix'],words,strict=True)):
        ideal=sum(x*y for x,y in zip(row,h,strict=True))%p
        if ideal!=value:mismatch.append(r0)
    require(mismatch==faulty,'controller telemetry mismatch in %d rows or wrong fault indices'%len(mismatch))
    cfg['phases']=[[nom+cfg['trim_unit']*(z if z<=p//2 else z-p)
                    for z,nom in zip(vals,phase,strict=True)]
                   for vals,phase in zip(table,cfg['phases'],strict=True)]
    return dict(fault_count=len(mismatch),trim_codes=len(h))

def schema(r,cfg):
    dgd=array(r['dgd'],(len(cfg['phases']),len(cfg['bands']),2),'DGD',1000.)
    for f in seq(r['filters'],len(cfg['delays']),'filters'):
        fields(f,{'real','imag','upper','atoms'})
        for key in ['real','imag']:array(f[key],(cfg['taps'],2,2),key,10.)
        number(f['upper'],0.,2.,'upper')
        atoms=f['atoms']
        require(type(atoms) is list and 1<=len(atoms)<=256,'atom count')
        for row in atoms:
            s,x,w=seq(row,3,'atom')
            integer(s,0,len(cfg['phases'])-1,'atom state')
            number(x,-math.pi,math.pi,'frequency')
            require(any(a<=x<=b for a,b in cfg['bands']),'atom outside passbands')
            number(w,0,1+1e-8,'weight')
        require(abs(math.fsum(val[2] for val in atoms)-1.)<=1.e-8,'atom weight normalization')
    require(type(r['best_delay']) is int and r['best_delay'] in cfg['delays'],'invalid best_delay')
    return dgd

def verify(r):
    fields(r,KEYS)
    cfg=json.loads((DATA/'line.json').read_text())
    diag=calibration(r,cfg)
    diag.update(controller(r,cfg))
    reported=schema(r,cfg)
    actual,bounds=grade(r['axes'],cfg,r['filters'])
    err=float(abs(actual-reported).max())
    require(err<=2e-5,'DGD discrepancy %.9g ps'%err)
    for delay,f,stats in zip(cfg['delays'],r['filters'],bounds,strict=True):
        u=f['upper']
        stats.update(delay=delay,declared=u,atoms=len(f['atoms']),gap=u-stats['dual'])
        require(-2e-7<=u-stats['primal']<=2e-6,'continuous loss bound at delay %d'%delay)
        require(-2e-7<=stats['gap']<=2e-5,'insufficient lower bound at delay %d'%delay)
    winner=cfg['delays'].index(r['best_delay'])
    require(all(bounds[winner]['declared']<b['dual'] for j,b in enumerate(bounds) if j!=winner),'latency dominance not certified')
    return dict(**diag,dgd_max_error_ps=err,bounds=bounds,best_delay=r['best_delay'])

def main():
    try:
        require(len(sys.argv)==2,'usage: check.py result.json')
        with np.errstate(invalid='raise',over='raise',divide='raise'):
            stats=verify(read_result(Path(sys.argv[1])))
        print(json.dumps(dict(reward=1,**stats),allow_nan=False,indent=2))
        return 0
    except Reject as e:
        print(json.dumps(dict(reward=0,reason=str(e))));return 1
if __name__=='__main__':sys.exit(main())
