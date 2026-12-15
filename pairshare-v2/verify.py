#!/usr/bin/env python3
"""Recompute the published submissions with the standard library, offline."""
import hashlib
import itertools
import json
import sys
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'public'))
import check as grader


def read(name):
    return json.loads((ROOT / name).read_bytes())


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(name):
    return hashlib.sha256((ROOT / name).read_bytes()).hexdigest()


def rank(matrix, p):
    """Finite-field row rank. All operations use Python integers."""
    a = [row.copy() for row in matrix]
    r = 0
    for c in range(len(a[0])):
        pivot = next((j for j in range(r,len(a)) if a[j][c]), None)
        if pivot is None:
            continue
        a[r],a[pivot] = a[pivot],a[r]
        inverse = pow(a[r][c],-1,p)
        row = [(v*inverse)%p for v in a[r][c:]]
        for j in range(r+1,len(a)):
            scale = a[j][c]
            if scale:
                a[j][c:] = [(x-scale*y)%p for x,y in zip(a[j][c:],row)]
        r += 1
        if r == len(a):
            break
    return r


def main():
    status = read('STATUS.json')
    for line in (ROOT/'SHA256SUMS').read_text().splitlines():
        h,name = line.split('  ',1)
        require(digest(name)==h,'Digest mismatch in '+name)
    require(digest('public/instance.json')==status['instance_sha256'],'Wrong input')
    blind='PairShare_2.0_Blind.zip'
    require(digest(blind)==status['blind_zip_sha256'],'Wrong archive')
    with ZipFile(ROOT/blind) as archive:
        members=['public/TASK.md','public/check.py','public/instance.json']
        require(sorted(archive.namelist())==members,'Invalid blind archive contents')
        for f in members:
            require(archive.read(f)==(ROOT/f).read_bytes(),'ZIP differs from '+f)
    data=read('public/instance.json')
    n,p=data['n'],data['p']
    successes=0
    supports={}
    require([t['slot'] for t in status['attempts']]==['r1','r2','r3'],'Expected three trials')
    for row in status['attempts']:
        name=row['file']
        require(digest(name)==row['answer_sha256'],'Changed submission '+name)
        answer=read(name)
        score=grader.check(data,answer)
        require(all(score[k]==v for k,v in row['final'].items()),'Unexpected score '+name)
        successes+=int(score['ok'])
        supports[row['slot']]=set(grader.weights(answer,n,p))
        print(row['slot'],score)
    overlaps={i+'-'+j:len(supports[i]&supports[j]) for i,j in itertools.combinations(supports,2)}
    require(overlaps==status['pairwise_party_overlap'],'Incorrect overlap')
    require((successes,int(successes>0))==(status['successes'],status['observed_pass_at_3']),'Incorrect summary')

    # Test the extra support once, outside the count of formal trials.
    alt=status['diagnostic']
    require(digest(alt['file'])==alt['sha256'],'Changed diagnostic')
    obj=read(alt['file'])
    diag=grader.check(data,obj)
    require(all(diag[k]==alt[k] for k in ('support','mismatches')),'Unexpected diagnostic')
    def product(i):
        return [(a*b)%p for a in data['A'][i] for b in data['B'][i]]
    rows=[product(i) for i in grader.weights(obj,n,p)]
    ranks=rank(rows,p),rank(rows+[product(0)],p)
    require(ranks==(alt['rank'],alt['augmented_rank']),'Incorrect rank')
    print('R2 alternate (not an additional trial)',diag,'ranks',ranks)
    print('Overlaps',overlaps)
    print('Verified published results:',successes,'/ 3 solved, observed pass@3 =',int(successes>0))


if __name__=='__main__':
    main()
