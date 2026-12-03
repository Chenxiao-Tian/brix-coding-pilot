# SpanWeave — immutable document revisions with stable positions

This is one original synthetic engineering task. Upgrade the supplied correct
small-input document implementation to meet the same behavior on very large
logical documents and many retained revisions. The service is an editor core:
clients edit at stable original-symbol positions, hide and restore named sets
of symbols, branch from old revisions, and keep reading old revisions.

Python 3.11+ and the standard library are sufficient. Acceptance measurements
use Linux x86-64 and the evaluator's recorded Python version. No external service,
network access, dependency installation, persistence, replica synchronization,
or concurrent use of an Engine instance is required.

## Editable surface

Modify or add source files only under `weave/`. You may add your own tests under
`submission_tests/`. Preserve `from weave import Engine, ContractError` and the
API below. `TASK.md`, `README.md`, `workloads.py`, the supplied `tests/`, and
`IMMUTABLE.json` are evaluator-owned. Internal representations and algorithms
are implementation choices. Do not tailor answers to test names or inspect
an evaluator's files, processes, or outputs.

## API

```python
from weave import Engine, ContractError

e = Engine()                         # empty retained revision 0
r1 = e.commit(0, [
    {"op": "insert", "id": "base", "anchor": None,
     "pattern": "abcd", "repeat": 2},
])
r2 = e.commit(r1, [
    {"op": "insert", "id": "note", "anchor": ("base", 1),
     "pattern": "XY", "repeat": 1},
    {"op": "hide", "id": "remove_b", "ranges": [("base", 1, 2)]},
])
assert e.slice(r2, 0, e.length(r2)) == "aXYcdabcd"
assert e.slice(r1, 0, 8) == "abcdabcd"
assert e.select(r2, 1) == ("note", 0, "X")
assert e.rank(r2, ("base", 1), "before") == 1
r3 = e.commit(r2, [{"op": "set", "id": "remove_b", "enabled": False}])
assert e.slice(r3, 0, e.length(r3)) == "abXYcdabcd"
```

`commit(base, edits)` returns the next revision number, a Python `int` excluding
`bool`. The first successful commit returns 1. Each successful commit advances
this number exactly once, including an empty batch or an idempotent edit.
Revision numbers belong to an Engine, and do not depend on the chosen base.
Any retained revision may be the base, so successive commits can create branches.
Existing revisions never change. There is no implicit current revision.

`edits` is a list or tuple of dictionaries. Edits are evaluated in the stated
order against the base plus preceding edits in this batch; a later edit may
refer to a run or effect created earlier in the same batch. Forward references
are invalid. The complete batch is atomic. A failed commit creates no revision,
does not consume a revision number or identifier, and changes no retained
revision or subsequent identifier availability.

All invalid API arguments raise the exported `ContractError`, a `ValueError`
subclass. Errors are recoverable; the same Engine remains usable. Unless stated
otherwise, integer inputs exclude booleans and floats. Exact field sets listed
below are required; unknown or missing fields are invalid.

## Symbols, runs, and ordering

A run identifier is a string matching `[A-Za-z0-9_-]{1,64}`. A successful
insertion permanently reserves its identifier in this Engine, including on
other branches and after a revision is released. An insertion cannot reuse
such an identifier. Run and effect identifiers are separate namespaces.

An insertion has exactly `op`, `id`, `anchor`, `pattern`, and `repeat`.
`op` is `"insert"`. `pattern` contains 1–64 Unicode scalar values; surrogate
code points U+D800–U+DFFF are rejected. `repeat` is a positive integer, with
`len(pattern) * repeat <= 10**12`. The run's original text is the conceptual
repetition of this pattern. Positions count Python Unicode code points, not
UTF-8 bytes, UTF-16 units, or grapheme clusters. Run offsets never change.

An atom is `(run_id, offset)`, where `0 <= offset < original_run_length`.
Lists are accepted wherever an input atom is accepted. Its run must exist in
the revision being used, even if that identifier exists on another branch.
An atom remains a valid anchor when hidden.

`anchor` is either `None` or an existing atom. Runs with anchor `None` are root
runs, ordered by ascending Python lexicographic order of their identifiers.
To traverse one run, visit its original atoms in offset order. Immediately
after each atom, visit all runs anchored to that atom in ascending identifier
order; traverse each such child run completely before continuing to the next
child or next original atom. Hidden atoms still have their structural place
in this traversal, and their child runs are still visited. This defines a
single total structural order, independent of insertion command order.

Root runs have nesting depth 1. A run anchored in a depth-d run has depth d+1.
The maximum supported depth is **32**; exceeding it is a contract error.

## Named hide effects and undo/redo

A hide edit has exactly `op`, `id`, and `ranges`, with `op == "hide"`.
Its effect identifier uses the same syntax as a run identifier. Successful
creation permanently reserves that effect identifier throughout the Engine.
The effect begins enabled. `ranges` is a list or tuple of triples
`(run_id, start, stop)`; list triples are accepted. Each interval is half-open,
must refer to a run present in this working revision, and must satisfy
`0 <= start < stop <= original_run_length`. An empty range list is valid.
The effect targets the **union** of these original atoms. Reordering,
splitting, duplicating, or overlapping ranges does not change that set.

An atom is visible exactly when no enabled effect targets it. A hide effect
on a parent run does not target characters owned by an inserted child run,
even when those characters appear between the hidden original atoms. Several
effects can hide the same atom; disabling one does not reveal it while another
enabled effect still targets it.

A set edit has exactly `op`, `id`, and `enabled`, with `op == "set"` and
`enabled` an actual Python `bool`. The named effect must exist in the working
revision. `False` disables that effect; `True` enables it. This is an
idempotent assignment, not an inversion. Undoing and redoing effects neither
changes structural order nor modifies any older revision.

## Queries and stable cursors

Every query requires a retained revision number. Returned integers are Python
`int` values, excluding `bool`; returned text is `str` and records are tuples.

| Method | Exact behavior |
| --- | --- |
| `length(revision)` | Number of visible atoms; arithmetic is exact. |
| `select(revision, index)` | At `0 <= index < length`, return `(run_id, original_offset, character)` for the indexed visible atom. |
| `rank(revision, atom, side="before")` | Count visible atoms structurally before the specified atom. With `side="after"`, additionally count that atom itself if visible. These two ranks coincide when it is hidden. Descendants of the atom are after both boundaries. Only `"before"` and `"after"` are valid sides. |
| `slice(revision, start, stop)` | Visible text in the half-open interval. Require `0 <= start <= stop <= length` and `stop-start <= 65,536`; do not clip invalid bounds. |
| `cursor(revision, position, bias="left")` | At a visible boundary `0 <= position <= length`, return `(left_atom_or_None, right_atom_or_None, bias)`. Atoms are the immediately preceding and following visible atoms in that revision. `None` denotes the start or end boundary. Bias is `"left"` or `"right"`. |
| `resolve(revision, cursor)` | Validate its three-part tuple/list, both non-None atoms, and bias. Let L be `rank(left,"after")` or 0, and R be `rank(right,"before")` or the revision length. Require `L <= R`. Return L for left bias and R for right bias. |
| `release(revision)` | Forget the retained revision, return `None`. Revision 0 cannot be released. Releasing an unknown/already released revision is an error. Other revisions remain readable, and reserved identifiers remain reserved. |

Cursor records are ordinary values and have no hidden registration step. Atom
pairs within them can be lists or tuples on input. A cursor from another branch
can be resolved only when both of its non-None anchors exist in the target
revision. A cursor created in an empty document has two None anchors: its left
bias remains at the start and its right bias follows the end of later text.

The visible ranks can change after insertion, hiding, or undo; the anchors keep
their identities. For example, a cursor between parent atoms can use left bias
to remain before newly inserted child text, or right bias to remain after it.

## Public resource envelope

The complete executable cases and expected-answer formulas are in
`workloads.py`. Use `--small` during development. The full cases are acceptance
requirements; additional semantic checks may use other identifiers, patterns,
valid nesting structures, overlaps, branch choices, and edit orders under the
same contract. No particular internal algorithm is required.

| Case | Initial logical symbols | Timed commits | Retained revisions | Main observations |
| --- | ---: | ---: | ---: | --- |
| `history` | 1,000,000,000,000 | 16,000 | 16,001 | Sibling insertions in permuted identifier order; select, slices, old revisions, and both cursor biases |
| `interleaved` | 1,002,048,000,000 | 2,400 | 2,402 | 2,048 child runs of one million symbols each; 64 overlapping parent-only effects; child visibility and anchors during undo/redo |
| `nested` | 32,000,000,000 | 1,200 | 1,201 | Depth-32 runs, two overlapping effects per run, descendant rank/select, and old revisions |

Each case allows **30 process CPU seconds for its update phase**, and **768 MiB
peak resident memory across all phases**. The evaluator records initialization,
updates, and verification separately through Linux process accounting at blocking
boundaries; it also polls CPU during updates and memory throughout. Time spent
waiting for the controller is not charged as CPU. Expected answers are prepared
before the timed phase. Final verification is outside that CPU limit.

A 120-second wall watchdog and 1,536-MiB address-space guard protect the runner.
The guard does not replace the 768-MiB RSS requirement. A watchdog expiration is
an infrastructure error requiring investigation, not by itself a legitimate
resource rejection or evidence of model difficulty. A semantic-phase wall
watchdog is handled the same way. The evaluator runs its passing reference
control before interpreting a non-reference submission's resource result.

All instances and operations in this task are single-process. Execution
metadata records CPU model, Python version, CPU accounting scope, memory scope,
and raw worker output. A correct implementation need not match the reference's
data structures. No model difficulty claim follows from the reference passing.

## Development and submission

```bash
python -m unittest discover -s tests -v
python workloads.py --case history --small
python workloads.py --case interleaved --small
python workloads.py --case nested --small
```

The starter is intentionally eager and suitable for small inputs. Running the
full cases on it can exhaust memory immediately. Submit the candidate directory
with changes limited to the editable surface. Automated passing remains subject
to implementation-integrity review; the evaluator is a trusted local engineering
runner, not an adversarial process-isolation boundary.
