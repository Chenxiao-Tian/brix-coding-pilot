# Deep hierarchies break search and text rendering

We stream a large hierarchy from a lazy adapter. With a chain deeper than Python’s recursion limit, an ordinary depth-first walk, a search, or a text rendering can raise RecursionError. Please fix this for callers of the existing anytree APIs.

Two details matter in our integration. The stop callback records each node it considers; a node must not be reported twice. Reading children can fetch data, so a pruned branch or a branch below the requested depth must stay untouched. Asking for just the first pre-order item or render row should remain cheap.

Please keep the library’s current ordering, rendering conventions and public interfaces. Use memory in proportion to the active path for traversal bookkeeping (excluding caller-provided collections, renderer lookahead and output). Avoid process-wide interpreter changes. Include regression tests a maintainer can run.

## Working in this snapshot

See PROVENANCE.md for the source. From this directory, use Python 3.10 or later and run:

    python -B -m unittest discover -s tests -v

Add focused tests under tests/. Return a patch against this snapshot that includes all changed files and new tests.
