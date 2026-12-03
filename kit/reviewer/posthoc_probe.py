"""Non-scoring follow-up after blind submission. Run with --patch or unchanged baseline."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent


def discover(project):
    sys.path.insert(0,str(project))
    from anytree import Node, PreOrderIter, PostOrderIter, RenderTree, ZigZagGroupIter
    events=[]
    class Lazy:
        def __init__(self,name,children=()):
            self.name=name
            self.children=children
    def many():
        for label in ('A','B','C','D'):
            events.append(label)
            yield Lazy(label)
    rows=iter(RenderTree(Lazy('root',many())))
    first=next(rows).node.name
    after_root=events.copy()
    second=next(rows).node.name
    after_first_child=events.copy()
    root=Node('root',children=[Node('x')]); calls=[]
    def stop(node):
        calls.append(node.name)
        return calls.count(node.name)>1
    yielded=[[n.name for n in group] for group in ZigZagGroupIter(root,stop=stop)]
    halt={}
    for iterator in (PreOrderIter,PostOrderIter):
        error=StopIteration('sentinel user callback')
        def stop_at_child(node):
            if node.name=='x':
                raise error
            return False
        try:
            delivered=[node.name for node in iterator(root,stop=stop_at_child)]
        except Exception as exc:
            halt[iterator.__name__]={'exception':type(exc).__name__,'original_cause':exc.__cause__ is error}
        else:
            halt[iterator.__name__]={'exception':None,'silently_completed_with':delivered}
    print(json.dumps({'callback_stopiteration':halt,'first_rows':[first,second],'sibling_reads_after_root':after_root,
                      'sibling_reads_after_first_child':after_first_child,'zigzag_calls':calls,
                      'zigzag_groups_with_stateful_stop':yielded}))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--patch',type=Path)
    parser.add_argument('--staged',type=Path,help=argparse.SUPPRESS)
    opts=parser.parse_args()
    if opts.staged:
        discover(opts.staged)
        return
    with tempfile.TemporaryDirectory() as temp:
        project=Path(temp)/'project'
        shutil.copytree(HERE.parent/'candidate',project,ignore=shutil.ignore_patterns('__pycache__'))
        if opts.patch:
            subprocess.run(['git','apply',str(opts.patch.resolve())],check=True,cwd=project)
        raw=subprocess.check_output([sys.executable,'-I','-B',str(Path(__file__).resolve()),'--staged',str(project)],text=True)
        result=json.loads(raw)
        result['additional_findings']={
            'single_sibling_lookahead':len(result['sibling_reads_after_first_child'])==2,
            'child_stopiteration_visible':all(z['exception']=='RuntimeError' and z.get('original_cause') for z in result['callback_stopiteration'].values()),
        }
        result['supplemental_pass']=all(result['additional_findings'].values())
        result['patch_sha256']=hashlib.sha256(opts.patch.read_bytes()).hexdigest() if opts.patch else None
        print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
