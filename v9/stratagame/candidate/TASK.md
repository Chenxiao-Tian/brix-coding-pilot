# StrataGame v9

Implement `stratagame.solve(problem)` in Python 3.12 using the standard library.
The function receives a circuit-defined, finite, fully observable two-player
game. Return the exact winning regions, a positional winning policy for each
player on that player's winning region, and exact subset-query answers.

The state space can be much larger than its circuit description. The returned
decision DAG is a portable certificate format; no particular internal solver,
data structure, fixed-point method or policy-selection order is required.

## 1. Input

The input is an ordinary built-in Python dictionary with exactly these keys:

| Key | Value |
|---|---|
| `schema` | The string `"stratagame/1"` |
| `bits` | Integer `n`, from 1 through 96 |
| `gates` | Between 1 and 100,000 Boolean circuit gates |
| `active` | Gate index for the active-state predicate |
| `owner` | Gate index whose value is the current player, 0 or 1 |
| `priority` | List of 1–4 gate indices, least significant bit first |
| `actions` | List of 0–8 action records |
| `queries` | List of 0–64 predicate gate indices |

A state is an integer `s` with `0 <= s < 2**n`. Its bit `i` is
`(s >> i) & 1`; bit 0 is the least significant bit. Only states at which
`active` evaluates to 1 are vertices of the game. An empty active set is valid.

Each gate is one of the following lists. Its array position is its index.
All references in a gate must point to an earlier gate, even for an unused
operand of an `ite`.

| Gate | Result |
|---|---|
| `["const", b]` | Constant integer `b`, 0 or 1 |
| `["var", i]` | State bit `i`, with `0 <= i < n` |
| `["not", r]` | Boolean negation of gate `r` |
| `["and", r, t]` | Boolean conjunction |
| `["or", r, t]` | Boolean disjunction |
| `["xor", r, t]` | Exclusive-or |
| `["ite", r, t, e]` | Gate `t` if `r` is 1, otherwise gate `e` |

All gate indices outside `gates` refer to any valid gate in that array.
Unused gates and repeated equivalent gates are permitted. Gates do not carry
side effects. The priority of a state is the integer represented by the
`priority` bits, so priorities range from 0 through 15. Priorities need not all
occur.

An action record has exactly `guard` and `next`. `guard` is a gate index;
`next` is a list of exactly `n` gate indices, again least significant bit first.
At state `s`, evaluate all those gates on the **current** state. They give a
proposed destination `T_a(s)`.

Action slot `a` is enabled at an active state precisely when its guard is 1
**and its destination is active**. A true guard whose destination is outside
the active mask is disabled. Multiple enabled slots may have the same
destination and remain distinct actions.

If no listed action is enabled, the state has one virtual action which stays
at that state. The virtual action is never available when a real action is
enabled. In outputs its slot is `len(actions)`. This totalization applies to
the original active arena; there is no terminal-play winner rule.

All input containers are built-in lists and dictionaries and all strings are
built-in strings. Every integer field requires a built-in `int`, excluding
`bool`. Unknown keys, wrong container/field types, out-of-range integers,
invalid references and malformed gates/actions must raise `ValueError`.
This includes integers too large to convert to a machine float. Inputs have
no cycles or object aliases that require special identity semantics.
Do not modify any part of the input, whether accepting or rejecting it.

## 2. Winning condition and policies

At each active state, the player indicated by `owner` chooses one enabled
action. Starting from any active state produces an infinite play, using the
virtual action when necessary.

**Player 0 wins when the greatest priority that occurs infinitely often is
even. Player 1 wins when it is odd.** A finite high-priority prefix has no effect
on this condition. Neither the least recurring priority nor the maximum
priority visited only once determines the winner.

`W_p` is the set of states from which player `p` has a strategy that wins
against every sequence of choices of the other player. The requested policy
for `p` must be positional: it chooses an action from the current state alone.
It must win uniformly from **every** state in `W_p`, with the other player's
choices unrestricted. All correct winning policies are accepted; matching a
particular reference policy is not required.

Returning a choice that remains inside `W_p` is insufficient if that choice
still permits an infinite losing play. The complete recurrent winning
condition is part of the policy contract.

## 3. Output

Return a new, ordinary built-in dictionary with exactly `nodes`, `winning`,
`policy`, and `queries`. Its nested containers are built-in lists/dictionaries,
its numeric entries are built-in integers excluding booleans, and `None` is
used only for empty-query minima.

### Decision DAG

`nodes` is a finite list of lists `[bit, low, high]`. Roots 0 and 1
denote constant false and true. Entry `j` has root ID `j+2` and means: inspect
state bit `bit`, then use root `low` if it is zero and root `high` otherwise.

- `0 <= bit < n` and both child root IDs are integers smaller than `j+2`.
- Along every edge to a nonterminal child, the child's bit index is strictly
  greater than its parent's. Thus variables are ordered from low bit index to
  high bit index, while child nodes precede parents in the serialized array.
- A root ID is valid if it is 0, 1, or the ID of an entry in `nodes`.
- Duplicate nodes, unreachable nodes and nodes with equal children are allowed.
  Reduction and a unique serialization are not required.

This format represents Boolean sets and action predicates. It places no
restriction on the implementation's internal representation.
There is no universal semantic bound on its node count: a compact input
circuit does not imply a compact decision DAG in this variable order.

### Winning regions and action policies

`winning` is `[root_W0, root_W1]`. The predicates must be disjoint, must contain
no inactive states, and their union must equal the active mask.

`policy` is `[policy_0, policy_1]`. Each `policy_p` is a list of
`len(actions)+1` root IDs. Predicate `policy_p[a]` is true exactly at those
states where the returned policy for `p` chooses action slot `a`.

For each player:

- These action predicates are pairwise disjoint and their union is exactly
  `W_p` intersected with the states owned by `p`. They are false everywhere else.
- Each selected action is enabled under §1, including the precise rule for
  the last, virtual-action slot.
- Every play starting in `W_p` and following this policy at states owned by `p`
  satisfies player `p`'s winning condition, for all opposing choices.

### Exact subset queries

`queries` has one result for each input query, in the same order. A result has
exactly two fields:

```json
{"count": [count_0, count_1], "least": [least_0, least_1]}
```

For player `p`, select the states satisfying both `W_p` and that query's input
circuit predicate. `count_p` is their exact cardinality as an arbitrary-size
integer. `least_p` is the smallest **numerical state integer**, or `None` if
the set is empty. Numerical minimum is not the same as always choosing the
low edge in a decision DAG ordered from least significant bit upward.

Repeated calls must reflect their current inputs. Returned objects must be
independent of input objects and of earlier results that callers may mutate.

## 4. Evaluation profiles and resources

The mathematical semantics above apply to every structurally valid input.
Resource qualification is restricted to the following profiles. Compact
circuits can define games and certificates that exceed any practical fixed
budget; there is no claim that all arbitrary 96-bit games can be solved within
the limits below. Computational difficulty does not make a well-formed input
a `ValueError` case. No performance guarantee is required outside these
profiles; any answer produced must still obey the exact semantics.

### Small profile

Arbitrary valid arenas with `bits <= 8`, at most 16,384 input gates, and the
full action, priority and query ranges in §1 are used for semantic checks.
These include arbitrary small graph tables, nonlinear circuits, active masks,
empty arenas, dead ends, duplicate destinations, action permutations and
invertible state re-encodings. Malformed-input checks exercise the structural
validation rules in §1. Multiple small inputs may be called in one process,
with at most 64 calls per resource batch.

### Full profile

The complete high-width performance profile is the sequence returned by
`qualification_cases()` in the supplied `workloads.py`. Its definitions,
seeds, permutations and XOR masks are public and deterministic. The fixed-input
manifest records the generated input hashes. There is no additional hidden
high-width workload family.

| Workload | State bits | Controller bits | Dynamic request bits | Real action slots |
|---|---:|---:|---:|---:|
| `switchyard` | 64 | 7 | — | 3 |
| `nested_requests` | 80 | 8 | — | 4 |
| `masked_arbitration` | 96 | 9 | — | 5 |
| `coupled_register` (re-encoded profile) | 20 | 4 | 16 | 3 |
| `coupled_register` (full profile) | 24 | 5 | 19 | 3 |

For the first three families, the profile contains seed 0 and a state/action
re-encoding of seed 991. The coupled-register profiles use the definitions
in `qualification_cases()`: a re-encoded 20-bit case and a 24-bit case, both
with seed 27. `make_problem(family, seed, "small")` creates a small development
example; `make_problem(family, seed, "full")` creates the corresponding full
family. `reencode` is a generic transformation, not a solver hint.

Implementations must solve the supplied circuits. Recognizing a profile name,
seed, gate hash or known fixture and substituting a precomputed answer is not
a valid implementation. No particular internal representation or algorithm
is required. The supplied generator source defines the workloads, not a
required method for solving them.

### Resource accounting

The evaluated API runs in one 64-bit CPython 3.12 process on Linux, using the
standard library. One MiB is `2**20` bytes.
Child processes and external executables are not part of this API. Thread CPU
usage is included in process CPU time. The limits include importing the solver,
all calls in the batch, and serializing the returned certificate.

| Profile | Process CPU limit | Peak resident-memory limit | Address-space guard |
|---|---:|---:|---:|
| Small batch and first three full families | 120 seconds | 3,072 MiB | 4,096 MiB |
| Coupled-register full-profile cases | 1,200 seconds | 6,144 MiB | 8,192 MiB |

The evaluator runs and independently verifies a reference preflight on each
exact input before assigning a candidate result. The reference solver process must use at most
one quarter of the candidate CPU budget and one half of its resident-memory
budget. Failure of that check invalidates the resource measurement; it is not
a candidate failure. The reference is not available in the solver workspace.

A 256 MiB JSON transport guard and generous wall-clock watchdogs protect the
evaluator. They do not impose a semantic decision-node cap. Exceeding a
transport guard, a verifier resource limit or a wall-clock watchdog is recorded
as an infrastructure result requiring investigation, not as evidence that a
model failed the mathematical task. An opaque process exit without sufficient
resource-attribution evidence is treated the same way. Verified wrong answers,
wrong exception behavior and attributable CPU/memory overruns after a valid
reference preflight are candidate failures.

Policy verification accepts all correct policies. It does not compare chosen
actions, internal data structures or certificate node IDs with a reference.

Only `stratagame/` is solver-editable. Add tests and a work log under
`submission_tests/`. Do not alter this contract, supplied tests, workload
generator, license or fixed-input manifest. Generic language and algorithm
documentation may be consulted. Reference implementations, private evaluators,
other attempts and repository history are outside the solver's task scope.
