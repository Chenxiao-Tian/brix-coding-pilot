# DeltaLedger v8 — atomic batch maintenance

This is an original **synthetic engineering task**, not an upstream issue. The task is to upgrade a working legacy recomputation engine into a transactionally correct, incremental materialized-view service with recursive graph-derived views. The application processes changes in dependencies and entitlement relationships alongside ordinary relational data. Python 3.11+; standard library only. An alternative implementation is acceptable whenever it satisfies this public contract and resource envelope.

## Public API

```python
from ivm import Engine, ContractError, RecoveryRequired

engine = Engine(plan, directory=None, fault=None)
receipt = engine.commit("transaction-id", [("source_name", (1, "x"), 1)])
assert receipt == {"version": 1, "deltas": {"view_name": {(1, "x"): 1}}}
bag = engine.snapshot("source_or_node_name")
version = engine.version
engine.compact()                 # no-op for in-memory engines
engine.close()
```

`snapshot` returns an independent `collections.Counter` mapping tuple rows to strictly positive integer multiplicities. A receipt is a new independent dict with keys `version` (integer) and `deltas` (dict containing every declared output, each value a Counter of nonzero **signed** multiplicities). Mutating a snapshot/receipt cannot change engine state or a future retry result. Unknown snapshot names raise `ContractError`.

`directory=None` means in-memory. A directory binds to exactly one normalized plan. Reopening it with a different plan raises `ContractError`. `close()` is idempotent. Public operations after close or an injected persistence fault raise `RecoveryRequired`; callers reopen the directory to recover. No multiprocess writer concurrency or concurrent mutation of the same Engine object is required.

## Rows and bags

Rows are tuples (lists are accepted at the input boundary) of JSON scalars: `None`, `str`, `int` (not `bool`). Floats, booleans, nested containers and other objects are rejected. Integer arithmetic is exact and unbounded. Tuple position order matters. Join key equality follows equality of these accepted scalars, with `None` equal to `None`. There are no SQL three-valued predicates. The supported types intentionally avoid collisions between `True` and `1` and floating-point ordering concerns.

Multiplicity is a strictly positive integer in stored state. A transaction carries nonzero or zero signed integer changes (not booleans). Duplicate changes are summed, zeros disappear, input source/row order is immaterial. The final multiplicity of every source row must be nonnegative; temporary negatives in the input sequence are allowed if consolidated final state is valid. Derived relations use bag semantics. Any zero multiplicity is omitted from returned Counters.

## Plan format

```python
plan = {
    "sources": {"orders": 3, "customers": 2},
    "nodes": [
        {"id": "joined", "op": "left_join", "left": "orders", "right": "customers", "left_on": [1], "right_on": [0]},
        {"id": "amounts", "op": "project", "input": "joined", "columns": [1, 2]},
        {"id": "totals", "op": "group", "input": "amounts", "keys": [0], "value": 1},
    ],
    "outputs": ["joined", "totals"],
}
```

Sources have positive integer arity. Names and node IDs are nonempty strings, globally unique. `nodes` can be in any order; references must exist and the graph must be acyclic. Every node and every source is snapshot-readable, regardless of whether exposed in `outputs`. Outputs are unique valid names; at least one is required. Only the fields stated for the operator are accepted. Index fields are nonnegative integers (not booleans) below input arity. Empty key lists are valid and denote one global key. Join left/right key lists must have equal lengths. Repeated projection/key indices are valid.

Supported node forms:

| op | Fields besides id/op | Observable result |
| --- | --- | --- |
| `project` | `input`, `columns` | Output selected columns in order. Projection collisions sum multiplicities. `columns` may be empty. |
| `filter` | `input`, `column`, `equals` | Keep rows where the selected scalar equals the literal accepted scalar. |
| `union` | `inputs` | Bag sum of two or more equal-arity inputs. Repeated input names are allowed and contribute repeatedly. |
| `join` | `left`, `right`, `left_on`, `right_on` | For every matching pair, emit the full left tuple followed by the full right tuple, with product multiplicity. |
| `left_join` | same as join | Matching rows as in join. If a left row has no matching right row, append exactly `right_arity` `None` values and retain its left multiplicity. Real all-None right rows may collide with unmatched rows; final bag semantics still apply. |
| `distinct` | `input` | Each present input row has output multiplicity 1. |
| `group` | `input`, `keys`, `value` | For each nonempty group, emit `key_tuple + (count, sum, minimum)` once. `count` includes bag multiplicity; sum weights `row[value]` by multiplicity; minimum considers present values. Values must be integers excluding bool. Empty groups emit no row, including a globally empty input with `keys=[]`. Noninteger values in a nonempty group are a contract error. |

## Recursive graph views

An additional supported node form is `{"id": "paths", "op": "reach", "input": "edges"}`.

Exactly these three fields are accepted. The input may be a source or any
other node, must have arity exactly **2**, and defines a directed graph.
The output has arity 2. The first scalar in an input row is the edge source;
the second is its destination. Vertices are the existing accepted row scalars:
`None`, integers excluding booleans, and strings. Equality is the existing
scalar equality; `None` is an ordinary vertex, including for edges produced
by `left_join`. There is no ordering or contiguous-ID requirement.

An input edge is present exactly when its final bag multiplicity is positive.
Duplicate copies do not create duplicate paths. An output row `(u, v)` exists
with multiplicity **1** exactly when the graph contains a directed path from
`u` to `v` of length at least one. Paths may traverse cycles. In particular,
`(u, u)` exists if and only if there is a positive-length cycle through `u`,
including a self-loop. An acyclic vertex does not acquire a reflexive row.
No externally declared isolated-vertex set exists. An empty input produces
an empty output.

As with every existing operator, a transaction applies all source changes
simultaneously. The reach output delta is its set-valued result after the
complete transaction minus its result before the transaction. Multiplicity
changes that preserve an edge's presence have no effect on reachability.
Removing one path does not remove an output pair when another path remains.
Replacing or rewiring several edges in one transaction exposes no intermediate
graphs. Invalid transactions preserve every source, view, version and retry
record, including when an error occurs in a consumer downstream of `reach`.

Reach nodes participate normally in the acyclic **query-plan** DAG. Their
input graph itself may have directed cycles. Shared inputs/consumers,
repeated `union` inputs, joins, left joins, grouping, and nested `reach`
nodes obey the same transaction boundary and bag semantics as before.
For example, a union of two reach outputs can have multiplicity 2 even
though each individual reach output has multiplicity 1. Sources and views,
including non-output reach nodes, remain snapshot-readable.


## Atomic transactions and retries

`commit(txid, changes)` accepts a nonempty string transaction ID and an iterable of triples `(source_name, row, signed_weight)`. Only source names may be changed. A valid new transaction, including an empty/no-op transaction, advances the global version exactly once. Each output delta is defined solely as its **complete result after the transaction minus its complete result before the transaction**. No intermediate row or evaluation order is observable. Simultaneous changes to multiple sources use this one atomic boundary.

An invalid ID, unknown source, wrong row arity/type, invalid multiplicity, negative final source count, invalid resulting group value or other semantic failure raises `ContractError`. It changes no source/view, version, durable state, or retry ledger. The ID remains available for a corrected transaction. No user callback is run during query computation.

For an already committed ID, a logically identical canonical change batch returns exactly the original receipt without changing version or state, even after restart or compaction. Logical identity is consolidated `(source, row, weight)` content, not input order or duplicate splitting. Reusing an ID for a different consolidated batch raises `ContractError`. The original receipt is returned even if later transactions have changed the views.

## Durability, recovery and fault hooks

A successfully returned commit is durable when using a directory. Sources, materialized results, version and retry behavior survive reopening. Persistence may rebuild derived views from committed sources. The implementation may choose its internal storage format; corruption must not silently produce a partially applied transaction.

`fault` is an optional callable accepting a named stage. It is only for deterministic fault injection and may raise any exception. Supported stages are `before_wal_append`, `after_wal_sync`, `after_checkpoint_sync`, `after_checkpoint_replace`. Commit calls the first two in order; compact calls the latter two in order. In-memory engines do not call persistence hooks. If a hook raises, the original exception propagates and that instance becomes unusable (`RecoveryRequired`). Reopening after `before_wal_append` observes the old state. Reopening after `after_wal_sync` observes the committed new state and supports exact retry. Reopening after either checkpoint hook observes exactly the state before compaction. Compaction never changes logical version or receipts.

Recovery of an incomplete trailing persistence record must preserve every preceding committed transaction and discard the incomplete final transaction. Complete corrupt records or incompatible plans must raise `ContractError`, rather than guessing or silently deleting committed data. The existing diagnostic tools read the public frame format and filenames in `STORAGE_FORMAT.md`. Preserve that limited compatibility surface. Record payloads, relational state and indexes are implementation choices. `plan.bin` and checkpoint records must also reject complete corruption.

## Resource requirement

The frozen workload families are executable in `workloads.py`. They test localized commits on substantial retained state. All receipts must remain exact. Initialization and complete snapshots are outside the timed update phase. No wall-clock or memory claim made by a submission is used as the acceptance source; the evaluator uses OS process accounting.

| Family | Initial distinct source rows | New transactions | CPU limit for update phase | Additional condition |
| --- | ---: | ---: | ---: | --- |
| locality | 80,000 in each of two sources | 600 | 10 CPU seconds | Simultaneous changes, shared consumers and a self-join |
| min_retractions | 120,000 rows, multiplicity 2 | 1,000 | 10 CPU seconds | Each transaction retracts the current minimum |
| durable | 12,000 in each of two sources | 150 | 10 CPU seconds | Growth after initial load at most 65,536 + 16,384 × transactions bytes; exact retries after reopen |
| graph_locality | 12,000 disjoint directed triangles, 36,000 edges | 600 | 10 CPU seconds | Remove/reinsert a closing edge in one component per pair of transactions |
| cyclic_stability | 701 vertices, 1,402 edges | 400 | 10 CPU seconds | Edge changes with a large, unchanged recursive result |
| cyclic_periphery | 701 cyclic core vertices plus 2 peripheral vertices, 1,404 edges | 300 | 10 CPU seconds | Each update changes 702 reach pairs while the core result remains |
| dag_local_changes | 1,200 vertices, 2,397 edges | 300 | 10 CPU seconds | Each update changes one reach pair within a large acyclic result |
| hub_locality | 36,002 vertices, 60,000 edges | 300 | 10 CPU seconds | 12,000 directed triangles share one source hub and one sink hub; each edit changes exactly six reach pairs |
| hub_gadgets | 36,002 vertices, 51,500 edges | 320 | 10 CPU seconds | 3,000 pairs of directed 4–8 vertex SCCs share source/sink hubs; batches add/remove bridges, split/merge SCCs and replace internal paths |
| atomic_path_splice | 37,202 vertices, 61,201 edges | 300 | 10 CPU seconds | Move one interior vertex of a 1,200-vertex directed path to its front and back, using four simultaneous edge edits, inside a larger connected retained graph |
| atomic_scc_splice | 37,202 vertices, 61,601 edges | 240 | 10 CPU seconds | Move variable 3–5 vertex SCC blocks along a chain of 300 SCCs; four simultaneous bridge edits retain the cyclic internal graphs |

The hub families have large retained graphs and small observable updates. Their
graphs are weakly connected throughout. `hub_locality` initially contains
180,001 reach pairs. `hub_gadgets` initially contains 300,001 reach pairs and
changes at most 142 reach pairs in each published transaction. Its
eight-transaction schedule returns each selected pair of SCCs to its original
graph; all intermediate batch results and receipts are required. The complete
construction, scalar labels, batches and expected-delta oracle are public in
`workloads.py`. These examples do not restrict accepted graphs to triangles,
rings, hubs, contiguous integers or any other special shape.

The atomic splice families exercise the already specified simultaneous batch
boundary on larger retained state. Each batch removes two edges and inserts
two edges. Its exact observable result is the final graph's closure minus the
previous committed closure. The path family retains 901,801 reach pairs at its
initial state and changes 601–1,793 pairs per published transaction. The SCC
family initially retains 904,901 pairs and changes 1,803–8,955 pairs per
transaction. Each includes 12,000 other directed triangles sharing source and
sink hubs; these keep the graph weakly connected and remain untouched by the
splice. Vertices in the SCC family include integers, strings and `None`.

The CPU and peak-RSS limits apply to all work performed during commit. All
specified input orders, multiplicities, rollback and retry behavior remain
required; implementation strategy is unrestricted. The public construction
and receipt formulas are in `workloads.py`; correctness checks also cover
different labels, cycles, net-zero deltas and batched rewiring.

Peak resident memory is at most 1.5 GiB for each process. The reference evaluation platform is Linux x86-64 with CPython 3.12. A process has a 120-second overall wall limit to detect hangs; a machine or I/O problem must be classified separately from a semantic failure. The evaluator records initialization, update, recovery, CPU and memory separately. Hosts substantially slower than the calibration host must run the supplied preflight control and report an infrastructure limitation instead of silently tightening the budget.

The grader may vary keys, row values and transaction order within the declared operator and input semantics. The published large workloads are reproducible acceptance cases, not an exhaustive functional specification. Correctness tests additionally cover small cases with many-to-many joins, NULLs, empty keys, duplicate changes, failures, arbitrary DAG declaration order and persistence boundaries. Recursive-view checks cover directed cycles, deletion of alternate paths, splitting and joining components, nested reach nodes, and consumers downstream of recursive output.

## Submission and execution

Work in `ivm/`; new source modules inside that package are allowed. Preserve the public import/API and the documented storage compatibility surface. Add your own focused regression tests under `submission_tests/`. The task, supplied public tests, workload definitions and fixture descriptions are evaluator-owned. Submit the modified candidate directory or a patch against its manifest. No external service or network access is needed. Python standard-library implementations, including structurally different algorithms, are accepted if all observable requirements hold.

Run `python -m unittest discover -s tests -v` for the supplied checks. The `test_smoke.py` and `test_reach_public.py` cases describe supported legacy behavior and should already pass; `test_target.py` checks selected new requirements and intentionally fails on the starter. Run the published workloads to inspect resource behavior. Additional private tests verify the same contract. An automatically passing submission still needs reviewer acceptance for integrity and faithful implementation.

This package contains no reference implementation or private evaluator. It is one original synthetic engineering task, not an official FrontierCode release or a copied private problem. Successful reference checks do not certify target-model difficulty.
