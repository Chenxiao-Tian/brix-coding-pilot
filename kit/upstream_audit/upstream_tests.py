"""Run the pinned upstream tests/ tree against the supplied snapshot using pytest."""
import argparse
import os
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path)
    args = parser.parse_args()
    snapshot = args.snapshot.resolve()
    sys.path.insert(0, str(snapshot))
    import anytree
    if Path(anytree.__file__).resolve() != snapshot / 'anytree' / '__init__.py':
        parser.error(f'Unexpected package loaded at {anytree.__file__}')
    os.environ.setdefault('PYTEST_DISABLE_PLUGIN_AUTOLOAD', '1')
    import pytest
    upstream = Path(__file__).resolve().parent / 'upstream'
    os.chdir(upstream)
    return pytest.main(['-q', '-o', 'addopts=', '-p', 'no:cacheprovider', str(upstream / 'tests')])


if __name__ == '__main__':
    sys.exit(main())
