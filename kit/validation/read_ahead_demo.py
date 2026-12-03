"""Measure lazy child items consumed before the first rendered child row."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

KIT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', type=Path)
    args = parser.parse_args()
    if args.snapshot:
        sys.path.insert(0, str(args.snapshot))
        from anytree import RenderTree
        consumed = []
        class Item:
            def __init__(self, name, children=()):
                self.name, self.children = name, children
        def children():
            for index in range(128):
                consumed.append(index)
                yield Item(str(index))
        rows = iter(RenderTree(Item('root', children())))
        assert next(rows).node.name == 'root'
        after_root = len(consumed)
        assert next(rows).node.name == '0'
        print(json.dumps({'siblings': 128, 'reads_after_root': after_root,
                          'reads_after_first_child': len(consumed)}))
        return
    records = {}
    for label, patch in [('reference_v2', KIT/'reference/patch_v2.diff'),
                          ('fresh_C', KIT/'runs/C/submission.patch')]:
        with tempfile.TemporaryDirectory(prefix='brix-read-demo-') as temp:
            repo = Path(temp)/'project'
            shutil.copytree(KIT/'candidate', repo)
            subprocess.run(['git', 'apply', str(patch)], cwd=repo, check=True, capture_output=True)
            result = subprocess.check_output([sys.executable, '-I', '-B', __file__, '--snapshot', str(repo)], text=True)
            records[label] = json.loads(result)
    print(json.dumps(records, indent=2))


if __name__ == '__main__':
    main()
