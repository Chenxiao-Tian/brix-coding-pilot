#!/usr/bin/env python3
"""Apply one patch to a temporary copy of the supplied source and run the local grader."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
CANDIDATE = HERE.parent / 'candidate'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, default=CANDIDATE,
                        help='unmodified candidate directory with the bundled source')
    parser.add_argument('--patch', type=Path,
                        help='unified git-style patch, relative to the candidate root. Omit for the unchanged baseline.')
    parser.add_argument('--output', type=Path, help='write the same JSON shown on stdout')
    args = parser.parse_args()
    patch = args.patch.resolve() if args.patch else None
    patch_hash = hashlib.sha256(patch.read_bytes()).hexdigest() if patch else None
    report = {'patch_sha256': patch_hash, 'python': sys.version.split()[0], 'status': 'error'}
    with tempfile.TemporaryDirectory(prefix='brix-eval-') as tmp:
        repo = Path(tmp) / 'project'
        shutil.copytree(args.base, repo, ignore=shutil.ignore_patterns('.git', '__pycache__', '*.pyc'))
        try:
            if patch:
                subprocess.run(['git', 'apply', '--whitespace=nowarn', str(patch)], cwd=repo,
                               check=True, capture_output=True, text=True, timeout=30)
            result = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'checks.py'), str(repo)],
                                    cwd=repo, check=True, capture_output=True, text=True, timeout=90)
            report.update(json.loads(result.stdout))
        except subprocess.CalledProcessError as error:
            report['error'] = ((error.stderr or '') + '\n' + (error.stdout or '')).strip()[-3000:]
        except (subprocess.TimeoutExpired, ValueError) as error:
            report['error'] = str(error)
    output = json.dumps(report, ensure_ascii=False, indent=2)
    print(output)
    if args.output:
        args.output.write_text(output + '\n', encoding='utf-8')
    return 0 if report['status'] == 'graded' else 2


if __name__ == '__main__':
    sys.exit(main())
