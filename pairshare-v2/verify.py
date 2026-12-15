#!/usr/bin/env python3
"""Recompute the published submissions with the standard library, offline."""
import argparse
import subprocess
import shutil
import tempfile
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


def replay(status, full):
    if not __debug__:
        raise RuntimeError("Run verification without Python -O")
    ref = status['internal_reference']
    expected = read('validation/oracle_replays.json')
    with tempfile.TemporaryDirectory() as tmp:
        run = Path(tmp)
        for f in ('reference/solve.py','public/instance.json'):
            shutil.copyfile(ROOT/f,run/Path(f).name)
        subprocess.run([sys.executable,'-I','-B','solve.py','instance.json','answer.json'],
                       cwd=run,check=True)
        ans = run/'answer.json'
        require(hashlib.sha256(ans.read_bytes()).hexdigest()==ref['answer_sha256'],
                'Fresh solver output differs from the recorded reference')
        def execute(script,*args):
            return subprocess.check_output([sys.executable,'-B',str(ROOT/script),*map(str,args)],
                                           cwd=run)
        for f in ('public/check.py','tests/crosscheck.py'):
            report=json.loads(execute(f,run/'instance.json',ans))
            require(report['ok'] and report['support']==136 and report['mismatches']==0,f)
            print(f,report)
        if not full:
            return
        ctrl=json.loads(execute('tests/controls.py',run/'instance.json',ans))
        require(ctrl==read('validation/checker_controls.json') and ctrl['passed']==38,'controls')
        scan=json.loads(execute('tests/layout_scan.py'))
        require(scan==read('validation/layout_scan.json') and len(scan['families'])==12,'layouts')
        dest=run/'experiments'
        log=execute('tests/replay_oracle.py',dest)
        actual=json.loads((dest/'oracle_replays.json').read_bytes())
        require(actual['generation_matches'] and actual['support_matches_design'],'regeneration')
        require(actual['base']['answer_sha256']==ref['answer_sha256'],'base')
        for group,total in [('transformed',3),('fresh',10)]:
            require(len(actual[group])==len(expected[group])==total,group)
            for x,y in zip(actual[group],expected[group]):
                require(x['public']['ok'] and x['independent']['ok'],group)
                for key in ('input_sha256','answer_sha256','solver_sha256','public','independent'):
                    require(x[key]==y[key],group+' '+key)
                if group=='transformed':
                    require(x['back_check']['ok'],'back check')
        print('Verified 38 controls, 12 layouts, 3 transformations and 10 fresh instances.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--oracle',action='store_true',help='recompute solution with NumPy')
    parser.add_argument('--full',action='store_true',help='include all oracle replays on Linux')
    args=parser.parse_args()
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
    ref=status['internal_reference']
    require(digest('reference/solve.py')==ref['solver_sha256'],'Wrong solver')
    require(digest('validation/oracle_answer.json')==ref['answer_sha256'],'Wrong reference answer')
    score=grader.check(data,read('validation/oracle_answer.json'))
    require(score['ok'] and score['support']==ref['support'] and not score['mismatches'],'Oracle failed')
    print('Saved Oracle',score)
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

    if args.oracle or args.full:
        replay(status,args.full)


if __name__=='__main__':
    main()
