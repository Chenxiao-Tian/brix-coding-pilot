"""Independent construction check. Rebuild the design from the fixture
specification, using polynomial arithmetic instead of the solver's equations.
This is a QA test only. The solver never calls this script."""
import hashlib
import random
from pathlib import Path
D,Q=14,1<<14
ROOT=Path(__file__).resolve().parents[1]

def mul(x,y):
    out=0
    while y:
        if y&1:out^=x
        y>>=1
        x<<=1
        if x&Q:x^=0x402b
    return out
def power(x,n):
    y=1
    while n:
        if n&1:y=mul(y,x)
        x=mul(x,x)
        n>>=1
    return y

assert (Q-1)==3*43*127
assert power(2,Q-1)==1
for p in [3,43,127]:assert power(2,(Q-1)//p)!=1
omega=power(2,(Q-1)//3)
triples=[1,omega,mul(omega,omega)]
assert len(set(triples))==3 and mul(omega,triples[2])==1
rng=random.Random(105910)
def basis():
    rows=[]
    pivots={}
    while len(rows)<D:
        x=rng.randrange(1,Q)
        y=x
        while y:
            j=y.bit_length()
            if j not in pivots:
                pivots[j]=y
                rows.append(x)
                break
            y^=pivots[j]
    return rows
def linear(rows,x):
    r=0
    for i in range(D):
        if (x>>i)&1:r^=rows[i]
    return r
pre,post=basis(),basis()
modes=[[power(y,e) for y in pre] for e in [1,4,64]]
xs=list(range(1,Q))
rng.shuffle(xs)
counts=[0]*3
ref=(ROOT/'answer.txt').read_bytes()
expected=bytearray()
for x in xs:
    k=triples.index(power(x,(Q-1)//3))
    counts[k]+=1
    row=[linear(post,mul(x,y)) for y in modes[k]]
    expected.extend((' '.join('%04x'%z for z in row)+'\n').encode())
assert expected==ref
print('classes',counts)
print('reconstructed answer SHA-256',hashlib.sha256(expected).hexdigest())
