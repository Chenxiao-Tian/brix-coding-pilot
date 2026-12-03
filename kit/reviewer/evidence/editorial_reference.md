# Reference review history

Reviewed `reference/patch.diff` against rubric v1.0. The frozen behavioral grader passed all six groups, the four added regression tests and the two supplied public tests. This assessment is a pilot-authoring review and makes no claim of upstream approval.

| Criterion | Award | Evidence in submitted change |
|---|---:|---|
| E1 | 8/8 | `_depth_first` keeps one sibling iterator plus the current parent for each active depth. The renderer maintains one per-depth iterator and a single mutable list of continuation flags; branch strings are created for the yielded row only. Both release a completed frame. The call to `node.children` can itself build the child tuple; that is part of the specified collection exclusion. |
| E2 | 7/7 | The common iterative helper is added to `AbstractIter` and called only by preorder and postorder. The existing initial root guard stays in place. Existing public method signatures, other traversal strategies, style objects, row formatting and `by_attr` implementations are retained; no dependency or interpreter setting changes. |
| E3 | 8/8 | Four new standard-library unit tests cover a beyond-limit chain through search, postorder and rendering, callback/cutoff behavior, reordered multiline rows and a sealed-node lazy-read guard. They pass in the submitted tree and replay independently with the public tests. |
| E4 | 7/7 | The shared helper makes preorder emission on entry and postorder emission on frame completion explicit. Renderer variable names distinguish levels, last siblings and continuation flags. Changes are limited to the iterator helper, its two callers, the renderer and tests. |

Initial desk review assigned 70/70 automatic + 30/30 editorial = 100/100. The later lazy-adapter observation below supersedes that judgment for v1. The reference was written specifically for the task; its passing score measures grader calibration, not model difficulty. Review limitations: the grader cannot establish universal semantic equivalence across arbitrary third-party node subclasses; runtime memory complexity was assessed by code inspection, not profiled.

## Reassessment after blind submissions

Reference v1, `reference/patch.diff`, hash `91b29b0ae6a67603da88d5069c708e11d88355ced064483ebcde76018828ec6a`, still passes the frozen 70-point software grader. The original E1 prose missed an extra, library-initiated copy when `childiter` is its default `list`. A generator supplying four siblings was consumed to its end before returning the first child; returning that row needs just two yielded siblings. Reassessed **E1 = 0/8** for this case, E2/E3/E4 remain 7/8/7, i.e. 22/30. The added v1.1 lookahead gate fails, hence the v1.1 gated result is **0**. The callback-exception probe passes.

Reference v2, `reference/patch_v2.diff`, hash `ecae8eb7164d5ed920e789a3e53d372e44a039fd670a2d269afd867ec1641f55`, preserves the traversal design while bypassing the eager copy only for default list ordering. Custom `childiter` transformations still run. It adds regression tests for sibling streaming and exceptional callback behavior. Nine submitted tests, the 139 frozen examples, all six original automated groups and both supplementary checks pass. The corrective change addresses E1; E2/E3/E4 remain satisfied. The internal v2 reference therefore receives **70 + 30 = 100/100**. This corrected reference is calibration evidence, not an independent attempt.
