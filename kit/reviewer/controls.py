"""Prepare and evaluate controlled ablations of the reference change."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,help='preserve control JSON reports in this directory')
    output=parser.parse_args().output_dir
    if output:
        output.mkdir(parents=True,exist_ok=True)
    reference=HERE.parent/'reference'/'patch.diff'
    diff=reference.read_text()
    sections=[s for s in re.split(r'(?=^diff --git )',diff,flags=re.M) if s]
    with tempfile.TemporaryDirectory() as tmp:
        stages={'unchanged':None,'reference':reference}
        for label,path in [('traversal_only','anytree/iterators/'),('render_only','anytree/render.py')]:
            parts=[s for s in sections if s.startswith('diff --git a/'+path)]
            if not parts:
                raise ValueError(f'No sections matched {label}')
            patch=Path(tmp)/(label+'.patch'); patch.write_text(''.join(parts))
            stages[label]=patch
        for name,p in stages.items():
            cmd=[sys.executable,'-B',str(HERE/'grade.py')]
            if p:
                cmd+=['--patch',str(p)]
            result=json.loads(subprocess.check_output(cmd,text=True))
            if output:
                (output/(name+'.json')).write_text(json.dumps(result,indent=2)+'\n')
            passed=','.join(g['id'] for g in result['blockers'] if g['pass'])
            print(f"{name}: {result['raw_automatic_points']}/70; passed={passed}; gate={result['automatic_gate_pass']}; submitted suite={result['submitted_suite']}")


if __name__=='__main__':
    main()
