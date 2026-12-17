"""Check the frozen construction after changing coordinates and message order.

This test never opens the stored answer. Run from next to the Oracle ZIP.
Only the three solver files and two public inputs are taken out of the archive.
"""
import hashlib
import io
import json
import random
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

D=14
Q=1 << D
root=Path(__file__).resolve().parent
archive=next(root.glob('*_Oracle.zip'))
rng=random.Random(2411)

def coordinate_change():
    # Add a randomly chosen coordinate to another, starting with the identity.
    table=list(range(Q))
    for _ in range(96):
        i,j=rng.sample(range(D),2)
        table=[x^(((x>>i)&1)<<j) for x in table]
    assert table[0]==0 and len(set(table))==Q
    return table

def plane(a,b,perm):
    return rng.sample([perm[a],perm[b],perm[a^b]],2)

def main(tmp):
    with ZipFile(archive) as z:
        for name in ('reference/solve.cpp','reference/labels.hpp','reference/split.hpp','public/check.cpp','public/planes.txt'):
            (tmp/Path(name).name).write_bytes(z.read(name))
    original=(tmp/'planes.txt').read_bytes()
    vals=[tuple(int(q,16) for q in line.split()) for line in original.splitlines()]
    assert len(vals)==Q-1
    inp,out=coordinate_change(), coordinate_change()
    rng.shuffle(vals)
    transformed=io.StringIO()
    for a,b,c,d in vals:
        print(*(f'{v:04x}' for v in plane(a,b,inp)+plane(c,d,out)),file=transformed)
    new=transformed.getvalue().encode('ascii')
    assert original!=new
    (tmp/'new.txt').write_bytes(new)
    for target in ('solve','check'):
        subprocess.run(['g++','-std=c++17','-O3','-march=native',tmp/(target+'.cpp'),'-o',tmp/target],check=True)
    ans=subprocess.run([tmp/'solve'],input=new,capture_output=True,check=True)
    (tmp/'new-answer.txt').write_bytes(ans.stdout)
    result=json.loads(subprocess.check_output([tmp/'check',tmp/'new.txt',tmp/'new-answer.txt']))
    assert result['score']==1
    print(json.dumps(dict(seed=2411,original_sha256=hashlib.sha256(original).hexdigest(),
                          relabeled_sha256=hashlib.sha256(new).hexdigest(),
                          new_answer_sha256=hashlib.sha256(ans.stdout).hexdigest(),
                          verdict=result),indent=2))

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as temp:
        main(Path(temp))
