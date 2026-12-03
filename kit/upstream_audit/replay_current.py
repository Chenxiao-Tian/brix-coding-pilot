"""Re-run pinned upstream tests and frozen examples on three selected snapshots.

Optional dependencies are pinned in test-requirements.txt. Core v3 grading
does not need these packages. Use only the bundled trusted patches.
"""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
KIT = HERE.parent


def tree_digest(root):
    h = hashlib.sha256()
    for file in sorted((root / 'anytree').rglob('*.py')):
        h.update(file.relative_to(root).as_posix().encode() + b'\0')
        h.update(hashlib.sha256(file.read_bytes()).digest())
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=HERE / 'current_results.json')
    args = parser.parse_args()
    records = []
    for name, patch in [('original', None), ('reference_v2', KIT/'reference/patch_v2.diff'),
                        ('fresh_C', KIT/'runs/C/submission.patch')]:
        with tempfile.TemporaryDirectory(prefix='brix-upstream-') as temp:
            snapshot = Path(temp)/'project'
            shutil.copytree(KIT/'candidate', snapshot, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
            if patch:
                subprocess.run(['git', 'apply', str(patch)], cwd=snapshot, check=True, capture_output=True)
            record = {'id': name, 'tree_sha256': tree_digest(snapshot),
                      'patch_sha256': hashlib.sha256(patch.read_bytes()).hexdigest() if patch else None}
            for label, command in [
                ('upstream_tests', [sys.executable, '-B', str(HERE/'upstream_tests.py'), str(snapshot)]),
                ('frozen_examples', [sys.executable, '-B', str(HERE/'package_doctests.py'), str(snapshot), '--docs'])]:
                result = subprocess.run(command, capture_output=True, text=True, timeout=180)
                item = {'exit_code': result.returncode, 'pass': result.returncode == 0,
                        'stdout': result.stdout, 'stderr': result.stderr}
                if label == 'frozen_examples' and result.returncode == 0:
                    item['counts'] = json.loads(result.stdout.strip().splitlines()[-1])
                if label == 'upstream_tests':
                    found = re.search(r'(\d+) passed', result.stdout)
                    item['passed_count'] = int(found.group(1)) if found else None
                record[label] = item
            records.append(record)
    report = {'recorded_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'python': sys.version, 'records': records,
              'pass': all(r[k]['pass'] for r in records for k in ['upstream_tests', 'frozen_examples'])}
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'pass': report['pass'], 'records': [
        {'id': r['id'], 'upstream_pass': r['upstream_tests']['pass'],
         'upstream_count': r['upstream_tests']['passed_count'],
         'examples': r['frozen_examples'].get('counts')} for r in records]}, indent=2))
    return 0 if report['pass'] else 1


if __name__ == '__main__':
    sys.exit(main())
