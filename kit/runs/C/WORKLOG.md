# Work log

## Implementation

Replaced recursive pre-order, post-order and text-render traversal with explicit iterator stacks. DFS retains one child iterator per active level; rendering also shares one mutable continuation path rather than retaining a copied path at every level. Traversal bookkeeping is O(active depth), excluding adapter-provided child collections, rendering lookahead and returned output. No interpreter recursion settings are changed.

The initial stop check remains in AbstractIter. Descendant checks are lazy, and each visited or pruned node is checked once. ZigZagGroupIter now reuses the already initialized level-group traversal, removing its duplicate root check too. Depth boundaries and stopped branches do not read children. Pre-order's first item and rendering's first row do not fetch children. Search entry points benefit through PreOrderIter; their return and count semantics remain unchanged.

Added 17 regression tests in tests/test_iterative_traversal.py, covering deep native trees, all search entry points (including cachedsearch wrappers), rendering rows/text, stop/filter callbacks, pruning, depth limits, lazy child generators, sibling lookahead, built-in/custom styles, child ordering, multiline attributes and empty attributes.

## Verification

Environment: Python 3.12.14. All commands below run from the project directory.

Before changes, the supplied suite ran 2 tests: test_deep_preorder failed with RecursionError; the shallow reproduction passed.

Final command:

```sh
python -B -m unittest discover -s tests -v
```

Actual result: 19 tests ran in 0.317 seconds; OK (no failures or errors).

Documentation compatibility command:

```sh
python -B - <<'PYTEST'
import doctest
import importlib

names = (
    'anytree.iterators.preorderiter',
    'anytree.iterators.postorderiter',
    'anytree.iterators.levelorderiter',
    'anytree.iterators.levelordergroupiter',
    'anytree.iterators.zigzaggroupiter',
    'anytree.render',
    'anytree.search',
)
failed = attempted = 0
for name in names:
    result = doctest.testmod(importlib.import_module(name))
    print(f'{name}: {result.attempted} examples, {result.failed} failures')
    failed += result.failed
    attempted += result.attempted
print(f'Total: {attempted} examples, {failed} failures')
raise SystemExit(bool(failed))
PYTEST
```

Actual result: 184 examples, 0 failures.

`git diff --check` passed. The exported patch passed `git apply --reverse --check ../submission/submission.patch` against the repaired working tree. The patch was generated with `git diff --binary HEAD` after marking the new test file with `git add -N`; it contains four production-file changes and the new test file.

Only this snapshot and its local baseline were consulted. No network, reference patch, hidden tests or external evaluation was used. These results describe the executed local checks only.

## Artifact

Patch SHA-256: 2d42c7ac477c4482a5696822bbd1766135a8904ba49f3a1a58774c5f7656cb10
