# v1.0 acceptance rubric for the original deep-tree change

All weights below are local pilot choices. Each of B1–B6 is a binary blocker. Every case in a group must pass. Passing all six earns 70 automatic points and permits the editorial review. If any blocker fails, the merge-readiness score is 0. The group-by-group diagnostic and raw points may still show partial progress. No implementation style, private helper name, patch hash or reference diff is prescribed.

| ID | Points | Observable requirement |
|---|---:|---|
| B1 | 15 | Deep preorder, postorder and search return the expected nodes and order. A supported operation must not call `sys.setrecursionlimit`. |
| B2 | 10 | Deep rendering and `by_attr` work with the expected branch prefix, fill and multiline output. |
| B3 | 15 | Both traversals preserve sibling and descendant order, pruning versus filtering, depth semantics and the specified callback invocation counts and timing. |
| B4 | 10 | Iterators stream and respect the requested depth without expanding a pruned, unopened sibling subtree or a node at its cutoff. User callback errors propagate. |
| B5 | 10 | Branch styles, custom child order, one-shot child iterators, row contents, repeated rendering, multiline values, rendering cutoff and lazy access behave as specified. |
| B6 | 10 | The 139 frozen upstream documentation examples from the two iterators, rendering and search continue to pass under the patched library. Existing public examples are replayed separately. |

A reviewer inspects the submitted diff after the machine run. Record Yes/No and concrete evidence for each item below. Each award is all-or-nothing. With all blockers passed, total = 70 + earned editorial points. Without completed review, publish only the automatic decision; a perfect local score is not upstream project endorsement.

| ID | Points | Review question |
|---|---:|---|
| E1 | 8 | Does the implementation retain traversal state along the active path, allowing the existing per-node child snapshots, formatting work and one-sibling lookahead, without materializing every subtree or retaining a complete branch-prefix history for every ancestor? |
| E2 | 7 | Is the repair confined to the relevant traversal/renderer code and related tests/docs, preserving public signatures, exception behavior and other traversal strategies? No new runtime dependency or global process setting. |
| E3 | 8 | Are new regression tests part of the proposed upstream change, runnable independently and covering a real deep-tree failure as well as a compatibility case (e.g. callback timing, depth cutoff or style/branch output)? |
| E4 | 7 | Can a reviewer verify the stack/update logic from readable names and concise code or local explanation, including how postorder exit and last-sibling indentation remain correct? No significant unrelated reformatting or dead implementation. |
