# Reference submission and reproduction

The reference is one implementation of the task in the sibling candidate directory. It is original pilot work over an Apache-2.0 runtime snapshot. It has not been submitted to upstream. An equally valid implementation can organize the work differently.

## Apply to a fresh copy

From the directory containing candidate/ and reference/:

    cp -R candidate /tmp/anytree-pilot-reference
    cd /tmp/anytree-pilot-reference
    git apply /absolute/path/to/reference/patch.diff
    python -B -m unittest discover -s tests -v

Use a fresh, nonexistent destination for each replay. No installation or network access is required. To run 184 examples already shipped inside seven relevant runtime modules (CPython 3.12.14 was used here):

    python -B - <<'PY'
    import doctest
    from anytree import render, search
    from anytree.iterators import levelordergroupiter, levelorderiter, postorderiter, preorderiter, zigzaggroupiter
    modules = (preorderiter, postorderiter, levelorderiter, levelordergroupiter, zigzaggroupiter, render, search)
    results = [doctest.testmod(module) for module in modules]
    print("attempted", sum(r.attempted for r in results), "failed", sum(r.failed for r in results))
    raise SystemExit(any(r.failed for r in results))
    PY

## Design choices

* anytree/iterators/abstractiter.py provides a shared explicit depth-first stack. PreOrderIter and PostOrderIter opt in. AbstractIter already checks the root against stop; subsequent nodes are checked on entry into their subtree. Breadth-first call paths are untouched.
* anytree/iterators/preorderiter.py and postorderiter.py select when to yield a node. Child iterators are retained only on the active branch; the next subtree is not entered before it is needed. A depth cutoff occurs before fetching children.
* anytree/render.py retains the active sibling iterators and one mutable list of continuation flags. It reuses the existing row formatter and one-item lookahead. Returned prefix and fill strings own their values.
* tests/test_deep_traversal.py exercises public search, post-order walks and render over a deep chain, callback ordering, cutoff and prune boundaries, and reversed one-shot formatting of multiline attributes.
* Bookkeeping uses O(h) frames for active height h. Children supplied by a node can themselves be snapshots. Ordinary traversal over n nodes is O(n) plus callback and children-access costs. Render output on a chain has quadratic total character volume because callers request full indentation on each row. by_attr materializes its output string by design.

Observed here: the 2 public tests and 4 added regressions passed. Across 7 existing modules, 184 doctest examples passed. These counts cover the shipped wheel content; upstream's full Git test suite was not present. See the independent grader for external acceptance results.
