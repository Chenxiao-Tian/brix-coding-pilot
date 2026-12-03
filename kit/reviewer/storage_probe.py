"""Observe path storage for trusted local candidate code; indicative, unscored."""
import argparse
import json
import sys
import tracemalloc
from pathlib import Path


class Chain:
    __slots__ = ("children",)

    def __init__(self, child=None):
        self.children = (child,) if child is not None else ()


def measure(render_tree, depth):
    root = Chain()
    for _ in range(depth - 1):
        root = Chain(root)
    tracemalloc.start()
    rows = iter(render_tree(root))
    count = 0
    for row in rows:
        count += 1
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert count == depth
    return peak


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="root directory containing the anytree package")
    args = parser.parse_args()
    sys.path.insert(0, str(args.source.resolve()))
    from anytree import RenderTree
    from anytree.render import AbstractStyle
    # Zero-width glyphs keep printed prefix lengths out of this storage check.
    style = AbstractStyle("", "", "")
    data = {str(n): measure(lambda r: RenderTree(r, style=style), n) for n in (200, 400, 800, 1600)}
    print(json.dumps({"python": sys.version.split()[0], "depth_to_peak_python_bytes": data}))


if __name__ == "__main__":
    main()
