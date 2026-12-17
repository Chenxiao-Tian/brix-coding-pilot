"""Solve from queries.json alone. No graph, generating parameter or cached solution."""
import itertools,json,sys,tempfile,subprocess
from pathlib import Path
from collections import defaultdict

def bits(n):
    while n:
        b=n&-n
        yield b.bit_length()-1
        n^=b

def basis(rows):
    piv={}
    for x in rows:
        while x:
            j=x.bit_length()-1
            if j not in piv:
                piv[j]=x
                break
            x^=piv[j]
    return list(piv.values())

def dependencies(rows):
    """All linear dependencies among bit-packed columns."""
    piv={}
    for i,x in enumerate(rows):
        rel=1<<i
        while x:
            j=x.bit_length()-1
            if j not in piv:
                piv[j]=(x,rel)
                break
            x^=piv[j][0]
            rel^=piv[j][1]
        if not x: yield rel

def residues(x,F):
    out=0
    for f in F:
        v=x
        while v>=32768: v^=f<<(v.bit_length()-16)
        out=out*32768+v
    return out

def fit(Q,F):
    # Columns of the Reed-Muller evaluation matrix.
    z=[residues(x,F) for x in Q]
    col=[sum(((v>>j)&1)<<i for i,v in enumerate(z)) for j in range(30)]
    def data():
        yield (), (1<<len(z))-1
        for deg in (1,2,3):
            for I in itertools.combinations(range(30),deg):
                row=col[I[0]]
                for i in I[1:]: row&=col[i]
                yield I,row
    mon,matrix=zip(*data())
    ker=list(dependencies(matrix))
    # The third finite differences are alternating trilinear forms.
    # Contract by all pairs of basis vectors. The result is a space of linear forms.
    covectors=[]
    for word in ker:
        D=defaultdict(int)
        for h in bits(word):
            if len(mon[h])!=3:continue
            a,b,c=mon[h]
            D[a,b]^=1<<c
            D[a,c]^=1<<b
            D[b,c]^=1<<a
        covectors.extend(D.values())
    forms=basis(covectors)
    labels=[sum(((x&f).bit_count()&1)<<j for j,f in enumerate(forms)) for x in z]
    print('factors',F,'nullity',len(ker),'support dimension',len(forms),
          'labels',len(set(labels)),file=sys.stderr)
    if len(forms)==29 and len(set(labels))==3906:return labels

def integrate(Q,left,right):
    graph=defaultdict(list)
    for x,l,r in zip(Q,left,right):
        u,v=(0,l),(1,r)
        graph[u].append((v,x));graph[v].append((u,x))
    values={}
    for root in sorted(graph):
        if root in values:continue
        values[root]=0
        queue=[root]
        for u in queue:
            for v,q in graph[u]:
                answer=values[u]^q
                if v in values:
                    if values[v]!=answer:return
                else:
                    values[v]=answer
                    queue.append(v)
    return {name:['%055x'%values[v] for v in sorted(graph) if v[0]==side]
            for side,name in enumerate(('left','right'))}

def solve(src,exe):
    data=json.loads(Path(src).read_text())
    Q=[int(v,16) for v in data]
    candidates=subprocess.check_output([str(Path(exe).resolve())],input='\n'.join(data)+'\n',text=True)
    rows=[list(map(int,line.split())) for line in candidates.splitlines()]
    print('prefix rank defects:',len(rows),file=sys.stderr)
    labels=[]
    for *F,rank in rows:
        label=fit(Q,F)
        if label is not None:labels.append(label)
    for left,right in itertools.combinations(labels,2):
        result=integrate(Q,left,right)
        if result:return result
    raise ValueError('no consistent projections')

if __name__=='__main__':
    if len(sys.argv) not in (3,4):sys.exit('usage: python3 solve.py queries.json answer.json [sieve]')
    with tempfile.TemporaryDirectory() as tmp:
        if len(sys.argv)==4: exe=sys.argv[3]
        else:
            exe=str(Path(tmp)/'sieve')
            subprocess.run(['g++','-std=c++17','-O3',str(Path(__file__).with_name('sieve.cpp')),'-o',exe],check=True)
        ans=solve(sys.argv[1],exe)
        Path(sys.argv[2]).write_text(json.dumps(ans,indent=2)+'\n')
