"""Tessera 14 v7 public test generator. No answer files produced."""
from random import Random
from argparse import ArgumentParser
from pathlib import Path
D,Q=14,1<<14
def apply(cols,word):
    z=0
    while word:
        bit=word&-word
        z^=cols[bit.bit_length()-1]
        word^=bit
    return z
def basis(rng):
    v=[];span={0}
    while len(v)<D:
        a=rng.randrange(1,Q)
        if a not in span:
            v.append(a)
            span.update([a^x for x in span])
    return v

def build(seed,path):
    rnd=Random(seed)
    exp=[1]
    for _ in range(Q-2):
        a=exp[-1]<<1
        exp.append(a^(Q+43) if a>=Q else a)
    assert len(set(exp))==Q-1 and 0 not in exp
    pre,post=basis(rnd),basis(rnd)
    log={x:i for i,x in enumerate(exp)}
    outs=[apply(post,x) for x in exp]*2
    logs=[[0]+[(log[apply(pre,i)]*e)%(Q-1) for i in range(1,Q)] for e in (1,4,64)]
    xs=list(range(1,Q));rnd.shuffle(xs)
    # The two permutations below use different binary bases.
    # A residue mod 5461 names an orbit under multiplication by a cube root of unity.
    orbits=list(range(5461))
    def assign():
        rnd.shuffle(orbits)
        tag=[-1]*5461
        for j,o in enumerate(orbits):
            if j>=277:tag[o]=int(j>=277+2592)
        return tag
    t1,t2=assign(),assign()
    left=[-1]+[t1[logs[0][x]%5461] for x in range(1,Q)]
    right=[-1]*Q
    for j in range(Q-1):right[outs[j]]=t2[j%5461]
    cnt=[[0]*Q for _ in range(2)]
    def probe(x,force=None):
        m=log[x];idx=logs[m%3]
        if force is None:
            a=rnd.randrange(1,Q)
        elif force[0]==0:a=force[1]
        else:
            y=outlog[force[1]]
            power=pow((1,4,64)[m%3],-1,Q-1)
            a=inv[((y-m)*power)%(Q-1)]
        u=outs[m+idx[a]]
        if left[a]<0 or right[u]!=left[a]:return None
        for _ in range(32):
            b=rnd.randrange(1,Q);c=a^b
            if left[b]<0 or left[c]<0 or left[c]<0:continue
            if (idx[a]-idx[b])%5461==0:continue
            v=outs[m+idx[b]];w=u^v
            if left[b]==right[v] and left[c]==right[w]:
                return (a,b,c),(u,v,w)
        return None
    outlog={outs[j]:j for j in range(Q-1)}
    inv=[0]*(Q-1)
    for j in range(1,Q):inv[logs[0][j]]=j
    lines=[]
    def change(p,step):
        for d in range(2):
            for u in p[d]:cnt[d][u]+=step
    for x in xs:
        p=None
        while p is None:p=probe(x)
        lines.append(p);change(p,1)
    # Cover every permitted word, while preserving previously covered words.
    for d,tag in enumerate([left,right]):
        for a in range(1,Q):
            if tag[a]<0 or cnt[d][a]:continue
            for attempt in range(100000):
                j=rnd.randrange(Q-1)
                old=lines[j]
                if min(cnt[k][u] for k in range(2) for u in old[k])<2:continue
                p=probe(xs[j],(d,a))
                if p is None:continue
                change(old,-1);change(p,1);lines[j]=p
                break
            else:raise RuntimeError('coverage limit')
    with Path(path).open('w',encoding='ascii',newline='\n') as out:
        for l,r in lines:
            print(*(f'{v:04x}' for v in sorted(l)[:2]+sorted(r)[:2]),file=out)
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('output')
    p.add_argument('--seed',type=int,default=105910)
    a=p.parse_args()
    build(a.seed,a.output)
