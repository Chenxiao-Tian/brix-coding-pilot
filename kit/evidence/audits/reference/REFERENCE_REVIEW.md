# Independent reference audit - 2026-12-03

Scope: inspect and run reference v2 and historical alternative B against the existing anytree 2.13.0 task. No production/release files were modified. This is AI-assisted code review and targeted functional testing, not upstream-maintainer signoff or an independent-model benchmark.

## Result

No new functional defect was reproduced within the audited task contract. Both implementations passed 15 additional targeted checks. These checks supplement, rather than replace, the existing frozen rubric and upstream regression replay.

The audited checks cover streaming order with filter/prune interaction; one stop call per considered node; error identity from children.__iter__, children.__next__, filter_, and stop; custom renderer transforms; the materialization boundary between default/builtin list and caller-supplied wrapper/sort transforms; and find/findall/find_by_attr/findall_by_attr.

## Precisely defined materialization boundary

For a 12-item one-shot sibling stream, after returning the root and then its first child, both implementations consumed:

- default childiter: 2 items;
- explicit builtin list: 2 items;
- caller-supplied lambda xs: list(xs): 12 items;
- caller-supplied sorting transform: 12 items.

The public signature remains childiter=list. Omitted versus explicitly passed builtin list cannot be distinguished by this implementation. Treat builtin list/default as an order-preserving streaming convention in the clarified task; do not claim preservation of historical list materialization timing. Custom wrappers and transforms are called normally. Caller-requested reordering/materialization must be accounted for separately from traversal bookkeeping.

## Space reasoning

Reference depth-first traversal stores one (parent, sibling_iterator) entry per open level, plus the root iterator. At exit, an entry is popped before the parent is returned in postorder. Apart from caller-owned child data and the iterator state required by the adapter, retained traversal state is O(h), where h is the active depth. There is no breadth-sized collection constructed by the added traversal helper.

Reference rendering stores one _is_last iterator and one continuation flag per active level. Each _is_last retains current/next sibling nodes, so its own retained state is O(1) per level. Prefix construction is O(h) per row, and each emitted row may itself be O(h) bytes. by_attr assembles the full output. Therefore no unconditional O(n) time or O(h) total-memory claim should be made for complete text rendering; the intended guarantee concerns traversal bookkeeping, excluding unavoidable output and caller transforms.

A standard anytree Node.children accessor returns a collection controlled by that node API. The traversal guarantee must not silently include the storage of the underlying tree or arbitrary adapter/transform state.

## Scope and fairness notes

1. The lazy-adapter contract should define legal finite rooted trees, child ordering, and one-shot behavior. Traversal while the hierarchy is being mutated, cycle detection, and arbitrary graph semantics are outside this task unless explicitly added.
2. RenderTree retains the original truth-value check on children. A custom children object whose __bool__/__len__ itself performs arbitrary reads can introduce effects beyond iteration; that behavior needs a stated adapter boundary rather than a hidden new criterion. Plain generators and the supplied one-shot streams work.
3. Root stop StopIteration remains governed by the original AbstractIter initialization boundary. It is already excluded from uniform exception scoring in v3. Do not add a contradictory new gate retrospectively.
4. Historical B additionally changes ZigZagGroupIter to avoid duplicate root stop calls. This is an adjacent change requiring E2 review; it is not automatic evidence of either acceptance or failure of the core DFS/render task.
5. A correct second implementation and a finite collection of probes improve confidence but do not prove the evaluator complete.

## Reproduction

python3 -I -B audit_reference.py --snapshot /absolute/path/to/patched/reference_v2
python3 -I -B audit_reference.py --snapshot /absolute/path/to/patched/alternative_B

All 15 checks return structured JSON. Source snapshots were copied from the immutable historical candidate and the named patches were applied with git apply.
