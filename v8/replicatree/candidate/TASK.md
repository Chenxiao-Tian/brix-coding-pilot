# ReplicaTree: causal histories, moves, and selective undo

Build the in-process engine for a replicated folder outline. A revision can
observe operations before their dependencies arrive. Independent revisions
can later merge. Folder moves, visibility assignments, and undo assignments
must yield the same result for the same observed operation set, regardless of
delivery order or merge shape. Old revisions remain queryable.

The included implementation is a correct dense starting point. It is too
expensive for the published histories. Replace or extend `replicatree/` while
preserving the contract below. You may add tests under `submission_tests/`.
Python 3.12 and its standard library are the supported runtime. The engine
runs in the calling process; do not launch child processes or use network
services. CPU and RSS used by threads within that process are included. The
operation API requires no filesystem I/O. Public API calls are sequential;
concurrent calls from multiple caller threads are outside the contract.

## Identities and initial state

`Engine(nodes)` accepts a list or tuple of distinct node names. A node name is
an exact `str` matching `[A-Za-z0-9_-]{1,64}`. `ROOT` is reserved and is not a
user node. Initially every node is a shown, direct child of `ROOT`.

An operation identity is a list or tuple `[clock, actor]`. `clock` is an exact
`int`, not a Boolean, with `0 < clock < 2**63`. `actor` is an exact `str`
matching `[A-Za-z0-9_-]{1,32}`. Identities are ordered by clock and then by the
ordinary case-sensitive lexicographic order of actor strings. Distinct actors
can use the same clock. This total order resolves concurrent operations.

There is no network service, automatic timestamp allocation, node creation,
physical node deletion, or global identity registry. The node universe is
fixed for one engine. A caller supplies valid operation identities and causal
dependencies. Revisions on incompatible branches may contain different
payloads for one identity; merging them must reject the conflict.

## Operation dictionaries

Every operation has exactly `id`, `deps`, `kind`, and the fields of its kind:

| Kind | Extra fields | Meaning when active |
|---|---|---|
| `move` | `node`, `parent` | Move the node and its current subtree beneath `parent`. |
| `show` | `node`, `value` | Assign the node's local visibility flag. |
| `enable` | `target`, `value` | Assign whether an earlier operation is active. |

`node` must be a user node. A move's `parent` may be any user node or `ROOT`.
Both assignment kinds require an exact Boolean `value`. `target` is an
operation identity. Unknown fields and missing fields are errors.

`deps` is a list or tuple of operation identities. Dependency order and
duplicates have no meaning. Each dependency's clock must be strictly smaller
than this operation's clock. An enable operation must include its target as
a direct dependency. Enable operations may target other enable operations.
The dependency need not have arrived yet. A dependency relation is therefore
acyclic even when some operations are still missing.

Canonical export sorts and deduplicates dependencies. Lists and tuples used
for identities or dependency sequences denote the same value. All specified
container types are exact: operation dictionaries must be exact `dict`
objects, and sequence arguments must be exact `list` or `tuple` objects;
container subclasses are not accepted. Scalar types are exact as well:
Boolean clocks, integer visibility values, scalar subclasses, floats, and
coercible objects are invalid.

## Meaning of a revision

A revision contains a finite **observed operation set**, including pending
operations. An operation is **ready** exactly when it is observed and all its
direct dependencies are observed and ready. Observed operations with no
dependencies are ready. Missing
dependencies leave operations pending; pending operations have no effect.
Disabling an operation does not make it unready or block its dependents.

Among ready operations, activeness is defined as follows. If no active enable
operation targets an operation, it is active. Otherwise its active flag is
the value of the greatest active enable operation targeting it. Targets
precede controllers, so this definition is well founded. In particular, a
later operation can disable an undo assignment and thereby restore an earlier
move. An inactive controller has no effect on its target. Concurrent enabled
controllers are resolved by operation-identity order.

The tree state is the result of considering ready `move` and `show` operations
in increasing identity order, starting from the initial state. Inactive
operations have no effect. An active move is ignored if its requested parent
is itself or one of its descendants **at that point in this ordered history**.
Otherwise it takes effect, including a move to the existing parent. Active
visibility assignments always take effect. A move that was previously
ignored may take effect after an earlier operation is disabled; its original
decision is not permanent.

Children are ordered by node name. Visible order is preorder from `ROOT`:
visit a shown node, then its children in name order; a hidden node and its
current descendants are omitted. `ROOT` is never returned. A locally shown
node may be invisible because an ancestor is hidden. Moving it out can make
it visible without changing its own flag. Structural parent relations always
include hidden nodes.

## Public API

Import `Engine` and `ContractError` from `replicatree`.

| Method | Result |
|---|---|
| `ingest(base, events)` | A new revision containing the base's observed set and the supplied list or tuple of operations. |
| `merge(left, right)` | A new revision containing the union of both observed sets, including pending operations. |
| `stats(revision)` | Exact dictionary `{"observed": int, "ready": int, "pending": int, "visible": int}`. |
| `parent(revision, node)` | Structural parent name. |
| `shown(revision, node)` | Local visibility Boolean. |
| `rank(revision, node)` | Zero-based visible preorder rank, or `None` if invisible. |
| `select(revision, index)` | Node name at a valid visible preorder index. |
| `slice(revision, start, stop)` | List of visible names in `[start, stop)`, with `0 <= start <= stop <= visible` and `stop-start <= 4096`. |
| `explain(revision, identity)` | One of the five strings defined below. |
| `export(revision)` | Fresh operation dictionaries in identity order, with list identities and sorted, unique list dependencies. |
| `release(revision)` | Release a nonzero revision; return `None`. |

`explain` returns `pending` for an unready observed operation, `disabled` for
an inactive ready operation, `control` for an active enable operation,
`cycle` for a rejected active move, and `applied` for every other active
action. A missing operation identity is an error. `ROOT` is not an argument
to `parent`, `shown`, or `rank`.

Revision `0` is initially available and cannot be released. Successful
`ingest` and `merge` calls return successive integer revisions beginning at
`1`, even when the resulting observed set equals an existing one. Empty
ingestion and duplicate identical delivery are valid. Failures allocate no
revision and change no existing revision. Equal identities must have equal
canonical payloads within an observed set; a conflict rejects the entire
ingest or merge. Mutation of inputs or returned exports cannot affect an
engine. An operation identity is reserved only by the revision containing it.

All revision numbers and query indices must be exact integers. Unknown or
released revisions, malformed input, invalid bounds, unknown nodes, and
conflicting operations raise `ContractError`, a subclass of `ValueError`.
No specific error message is required. Exceptions must be atomic. Output
types are part of the contract.

## Workloads and resources

`workloads.py` specifies three reproducible families. Full grading uses their
published sizes and seeds chosen before a run. Generic small histories are
also checked by an independent evaluator, including deeper trees, overlapping
dependencies, control chains, branch merges, invalid operations, old views,
and changes to historical cycle decisions. The semantic contract is not
restricted to the shapes of the resource fixtures.

| Family | Full-size dimensions |
|---|---|
| `branch_merge` | 4,008 nodes, 4,000 fork/merge rounds, both merge orders, all resulting merge views retained. |
| `retroactive` | 3,600 nodes, 7,200 initial actions, 6,000 later controls addressing historical moves or earlier controls, all resulting views retained. |
| `causal_reorder` | 2,406 nodes, 3,000 four-operation delivery rounds, temporary missing dependencies and retained historical samples. |

Each family runs in a fresh Linux x86-64 CPython 3.12 process. The update phase
has a **30 CPU-second** limit; peak process RSS across all phases is limited
to **768 MiB**. Initialization and final verification are measured separately
from update CPU. The worker has a 1,536 MiB address-space guard. A 180-second
overall wall watchdog is an infrastructure diagnostic, not evidence that a
model failed to solve the task. A reference preflight must pass before a
submission's resource result is considered valid. Host or evaluator failures
are not coding failures.

These are **program execution** limits, not a time or token limit for the
coding agent. No short coding deadline is imposed by this candidate package.

Do not edit this file, `README.md`, `workloads.py`, `tests/test_public.py`, or
`IMMUTABLE.json`. The implementation may use any correct general algorithm;
there is no required data structure or source-code shape. Fixture recognition,
precomputed answers, importing evaluation drivers, modifying the evaluator,
and task-specific access outside the assigned candidate are not permitted.
The candidate is not a security sandbox: the evaluation host is responsible
for actual process and filesystem isolation.
