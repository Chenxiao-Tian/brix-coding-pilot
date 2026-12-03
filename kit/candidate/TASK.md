# Deep hierarchies break search and text rendering

Task ID: `brix-anytree-streaming-001` | Contract revision: `4.0`

We stream a large hierarchy from a lazy adapter. With a chain deeper than Python's recursion limit, a depth-first walk, a search, or text rendering can raise `RecursionError`. Fix this for callers of the existing anytree APIs. The integration also needs incremental access: fetching children can be expensive, and callers often stop consuming results early.

## What callers need

Make `PreOrderIter`, `PostOrderIter`, the search functions that use them, and `RenderTree` (including `by_attr`) work on deep hierarchies. Preserve node identity, natural sibling order, the existing rendering conventions, and public call signatures. Avoid process-wide interpreter changes.

Keep filtering distinct from pruning: rejecting a node with `filter_` does not prune its descendants; `stop` excludes that node and its descendants. Call `stop` once for each node actually considered. Do not read a pruned node's children or children below the requested depth. Preserve the existing API's depth conventions, including its treatment of non-positive `maxlevel` values. A caller requesting only the first pre-order item or render row must not fetch the root's children.

The adapter exposes node objects with the attributes used by the chosen API (`name` by default for attribute search/rendering) and a `children` property returning an ordered iterable. That iterable may be a one-shot iterator. Its truth-value check, if any, must not fetch or consume its stream. Accesses and callback calls may be observable or may raise errors. Each trial uses fresh input; reusing an exhausted adapter is not required. Standard anytree nodes remain supported. Inputs are finite acyclic trees; mutation during iteration is out of scope.

For this integration, omitted `childiter` and `childiter=list` both mean order-preserving streaming: they must not eagerly materialize a lazy child stream. Other supplied callables are invoked normally. A caller may deliberately materialize or sort children using a wrapper such as `lambda xs: list(xs)` or `sorted`; that callable's own storage and reads are outside the default-streaming guarantee. Default rendering may retain one sibling of lookahead per active level to determine branch endings. It must not consume the rest of a sibling stream before returning the next row.

Propagate callback and adapter failures according to the ordinary Python execution boundary. Do not turn a callback failure into filtering, pruning, or successful completion. Normal iterator exhaustion still ends that iterator. Preserve established behavior where no new streaming requirement conflicts with it. In particular, this request intentionally permits replacing the old post-order traversal's batch `stop` calls with on-demand calls; it does not require all historical callback or built-in-list materialization timing to remain identical.

Keep the traversal's own retained bookkeeping proportional to the active path. This excludes the input representation, storage inside caller-provided adapters or transforms, and produced output. The permitted one-sibling lookahead is part of the renderer's O(h) bookkeeping. A method that collects all output, such as `by_attr`, may require storage for that output. State any material compatibility or complexity qualifications in your handoff.

## Working in this snapshot

This is a fixed runtime snapshot, not the full upstream repository. See `PROVENANCE.md`, `UPSTREAM_METADATA.txt`, and `LICENSE`. Use Python 3.10 or later. The public reproductions use only the Python standard library:

    python -B -m unittest discover -s tests -v

Return a unified Git patch against this snapshot, with production changes under `anytree/` and focused regression tests under `tests/`. Keep the supplied public reproductions intact and add your tests. Include new files in the patch. Tests you claim as evidence must actually execute; skipped or expected-failure tests alone do not demonstrate a fix. Describe the behavior and reasoning behind the change in a short handoff. No new third-party runtime dependencies are needed for this task.
