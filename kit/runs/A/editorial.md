# Blind submission A

The frozen v1 executable grader passed B1–B6 (70/70 automatic), 139 frozen upstream documentation examples, and all 8 submitted unit tests. Subsequent inspection found a caller-visible regression in the original B4 category. The v1.1 executable follow-up triggers it in preorder and postorder. A `stop` callback on a child raises a specific `StopIteration`; in the original package that becomes `RuntimeError` with the original exception as cause. A wraps the predicate in `filterfalse`; its traversal interprets the exception as exhaustion and returns only the root without an error. This is a missed failure in v1.0, not a change in the submitted patch. Local v1.1 gated composite = **0**, irrespective of rollout quality points.

| Frozen editorial item | Award | Evidence |
|---|---:|---|
| E1 | 8/8 | DFS keeps one active sibling iterator per ancestor; the renderer reuses one prefix-flag list and streams the default order with one sibling of lookahead, verified by the supplemental probe. |
| E2 | 0/7 | The child callback failure changes both DFS APIs’ observable exception behavior. Separately, A also modified `ZigZagGroupIter` to skip a second root `stop`; this is a defensible reading of the request across iterators, but changes breadth-first behavior for stateful callers. |
| E3 | 8/8 | Six added unit tests complement the original two. They exercise deep search/postorder/rendering, callback counts, depth limits, lazy input, custom sibling order and multiline rendering. |
| E4 | 7/7 | Shared entry/exit traversal frames and deterministic renderer flag updates are localized and understandable; tests illustrate the chosen semantics. |

The editorial figure alone is 23/30. It does not override the newly reproduced functional blocker. This review was performed after observing submitted work; the scoring rubric and original automated probes had been frozen beforehand.
