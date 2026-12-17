"""Recompute the finite rank and counting checks in UNIQUENESS.md, without seeds."""
import os,sys,json
from pathlib import Path
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[n]='2'
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'reference'))
from field import P,basis,mons,nullspace,reduce,evaluate,prolong,residue,np
def run():
    inp=json.loads((root/'reference/answer.json').read_text())
    X=np.array(inp['X'])
    with np.load(root/'public/traces.npz') as t:
        u,v,D=t['u'],t['v'],t['D'].astype(np.int64)
    Y=(D@np.array([[pow(r,k,P) for k in (2,4,6)] for r in range(255)]))%P
    good=Y[:,0]!=0
    assert np.all(Y[~good,1:]!=0)
    report={'nonzero_second':int(good.sum()),'fallback_with_fourth_and_sixth':int((~good).sum())}
    def delta(m,K):
        return evaluate(u[:K],mons(m))-evaluate(v[:K],mons(m))
    i,j=np.triu_indices(36)
    q=delta(2,1400)
    A=np.c_[q[:,i]*q[:,j]*Y[:1400,1,None],-delta(4,1400)*Y[:1400,0,None]**2]
    report['lift_rank_first_1400']=len(reduce(residue(A))[0])
    assert report['lift_rank_first_1400']==995
    del A
    ranks={}
    for m in (2,4,6,8):
        a=evaluate(u[good],mons(m))
        for i in range(0,len(a),512):
            a[i:i+512]-=evaluate(v[good][i:i+512],mons(m))
        ranks[str(m)]=len(reduce(a)[0])
        assert ranks[str(m)]==len(mons(m))
        del a
    report['interpolation']=ranks
    i,j=np.triu_indices(26,1)
    T=(X[j]-X[i])%P; w=((i+1)*(j+1))%P
    E=evaluate(T,basis([0,2,4]))
    H=residue(E.T@(E*w[:,None]))
    K=nullspace(H)
    assert K.shape==(42,367) and not residue(E@K.T).any()
    report['moment_rank']=367-len(K)
    A=prolong(K,basis([0,2,4]),basis([1,3]),basis([1,3,5,7]))
    r=len(reduce(A)[0])
    report['prolongation']={'shape':list(A.shape),'rank':r,'nullity':A.shape[1]-r}
    assert r==4027
    tag={tuple(s):int(a) for t,a in zip(T,w) for s in (t,(-t)%P)}
    assert len(tag)==650
    assert list(zip((i[w==2]+1).tolist(),(j[w==2]+1).tolist()))==[(1,2)]
    count=[]
    for g in range(3,27):
        pairs=[t for t,a in tag.items() if a==g and tag.get(tuple((np.array(t)-X[1])%P))==2*g]
        assert pairs==[tuple(X[g-1])]
        count.append(len(pairs))
    report.update({'weight_two_pairs':1,'signed_choices_gain_3_to_26':count})
    return report
if __name__=='__main__':
    print(json.dumps(run(),indent=2))
