"""Run fixed upstream examples against a selected anytree implementation."""
import argparse
import doctest
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import warnings


def load_package(snapshot):
    sys.path.insert(0, str(snapshot))
    module = importlib.import_module('anytree')
    expected = snapshot / 'anytree' / '__init__.py'
    if Path(module.__file__).resolve() != expected:
        raise ValueError(f'Expected package at {expected}, loaded {module.__file__}')


def collect(frozen):
    load_package(frozen)
    cases = []
    finder = doctest.DocTestFinder()
    for file in sorted((frozen / 'anytree').rglob('*.py')):
        parts = list(file.relative_to(frozen).with_suffix('').parts)
        if parts[-1] == '__init__':
            parts.pop()
        name = '.'.join(parts)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', DeprecationWarning)
            module = importlib.import_module(name)
        for item in finder.find(module):
            if item.examples:
                cases.append([name, item.name, item.docstring, str(file.relative_to(frozen)), item.lineno])
    print(json.dumps(cases))


def run(snapshot, frozen, documentation):
    output = subprocess.check_output([sys.executable, '-B', __file__, str(frozen), '--collect'], text=True)
    load_package(snapshot)
    totals = {'package': [0, 0, 0], 'documentation': [0, 0, 0]}
    parser = doctest.DocTestParser()
    tests = []
    for name, label, docstring, filename, line in json.loads(output):
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', DeprecationWarning)
            module = importlib.import_module(name)
        example = parser.get_doctest(docstring, dict(vars(module)), label, filename, line)
        tests.append(('package', example))
    if documentation:
        for document in sorted((Path(__file__).parent / 'upstream/docs').rglob('*.rst')):
            example = parser.get_doctest(document.read_text(encoding='utf-8'), {}, document.name, str(document), 0)
            if example.examples:
                tests.append(('documentation', example))
    previous = Path.cwd()
    for kind, test in tests:
        runner = doctest.DocTestRunner(optionflags=doctest.ELLIPSIS)
        with tempfile.TemporaryDirectory() as directory:
            os.chdir(directory)
            try:
                runner.run(test)
            finally:
                os.chdir(previous)
        totals[kind][0] += 1
        totals[kind][1] += runner.tries
        totals[kind][2] += runner.failures
    print(json.dumps({k: {'groups': g, 'examples': n, 'failed': f} for k, (g, n, f) in totals.items() if g}, sort_keys=True))
    return any(f for _, _, f in totals.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path, help='Directory containing anytree/__init__.py')
    parser.add_argument('--frozen', type=Path, default=Path(__file__).resolve().parent.parent / 'candidate', help='Unmodified 2.13.0 snapshot supplying all reference docstrings')
    parser.add_argument('--docs', action='store_true', help='Also run separate upstream documentation examples; requires PyYAML')
    parser.add_argument('--collect', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.collect:
        collect(args.snapshot.resolve())
        return 0
    return run(args.snapshot.resolve(), args.frozen.resolve(), args.docs)


if __name__ == '__main__':
    sys.exit(main())
