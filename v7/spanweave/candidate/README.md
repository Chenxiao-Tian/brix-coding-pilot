# SpanWeave candidate

Start with [TASK.md](TASK.md). Implement a document engine with stable atom
positions, immutable branching revisions, nested insertions, and overlapping
named hide effects under a public large-document resource envelope.

The supplied `weave/` implementation is a correct dense small-input starter.
Only `weave/` and added `submission_tests/` are editable. Python's standard
library is sufficient; no installation or network access is needed.

Run the supplied tests with `python -m unittest discover -s tests -v`, then use
`python workloads.py --case history --small` and the other cases while
developing. The authoritative full sizes and limits are in `TASK.md`.

This directory alone is solver input. The reviewer bundle and reference are
not part of the candidate distribution. This is an original synthetic task,
not a claimed upstream issue or an official Brix difficulty result.
