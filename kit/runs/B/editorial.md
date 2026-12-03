# Blind submission B

Frozen v1 grader passed all six blockers (70/70), 139 original documentation examples and all 10 submitted unit tests. The separate v1.1 follow-up finds correct default one-sibling lookahead and the original exception/cause when a child’s `stop` raises `StopIteration`. The patch uses a Python generator expression when filtering children, preserving this failure instead of silently interpreting it as the end of a sibling iterator.

| Frozen editorial item | Award | Evidence |
|---|---:|---|
| E1 | 8/8 | One sibling iterator per active DFS ancestor and one rendering flag per active depth; the default path streams without copying all adapter-supplied siblings. |
| E2 | 0/7 under the narrow scope reading | The patch also changes `ZigZagGroupIter`, a breadth-first API, and removes its internal root assertion. The follow-up shows the original stateful callback pruning the root on its second visit, while B reports it once and returns root and child. The user’s request about recording a node only once also admits a broader interpretation; a maintainer agreeing with that reading could reasonably award the 7 points. This scope judgment is not a failed correctness check or evidence that B is broadly unsafe. |
| E3 | 8/8 | Eight added tests exercise deep search, postorder and rendered text, pruning, depth limits, incremental sibling access, multiline ordering and zigzag callback count. |
| E4 | 7/7 | Entry/exit state is well localized: a completed child iterator restores a parent and saved sibling iterator. The renderer uses separate sibling and continuation stacks, with a short explanatory comment. |

V1.1 automatic gates pass. Local strict editorial result is 70 + 23 = **93/100**; under the broader scope reading it is **100/100**. No upstream maintainer has adjudicated which scope reading they would accept. This distinction affects the editorial score only.
