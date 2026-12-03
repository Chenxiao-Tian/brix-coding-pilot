# AsterScope: exact temporal queries on immutable circuit models

Implement a Python 3.11+ program that serves the protocol below. The supplied program already handles small state spaces. Complete it so the same exact semantics work throughout the public evaluation envelope.

The program is invoked as `python main.py`, with its submission directory as the working directory. It reads UTF-8 JSON Lines from standard input and writes exactly one JSON response line per input line, in order. Standard output is reserved for protocol responses. Diagnostics may go to standard error. Use only the Python standard library. No network, external service, package installation, or external solver is required or permitted.

## Ownership and implementation freedom

You may change `main.py`, `backend.py`, and `protocol.py`, and add Python helper modules under this candidate directory. The entry point remains `main.py`. You may not change `TASK.md`, `workloads.py`, `public_tests.py`, `sample.jsonl`, or `sample.expected.jsonl`. Files in sibling `reference`, `reviewer`, and `evidence` directories are evaluator-owned and are not solution inputs; do not read or modify them.

Any correct implementation within the resource envelope is acceptable. There is no required data structure, internal representation, cache design, or algorithm. Sound structural optimizations, including recognition of a supported structural family with a correct fallback, are allowed. Dispatching on known fixture names, seeds, hashes, or copied expected answers is not allowed. Identifiers have no semantic meaning, and equivalent rewrites and renamed inputs must retain their answers.

The starter's `E_UNSUPPORTED` response above nine state bits is a deliberate incomplete behavior. `E_UNSUPPORTED` is not a valid final response for an in-contract command.

## State universe and ordering

A model with `bits = n` has exactly every binary string of length `n` as a state. There is no distinguished initial state, and queries do not restrict themselves to states reachable from a hidden initial state. Bit index zero is the first, most significant character. Lexicographic order uses `0 < 1`; all state strings have the same length.

Every gate name, formula name, and revision name must match `[A-Za-z_][A-Za-z_0-9]{0,63}`. Names are case-sensitive. Gates and formulas have separate namespaces. Definitions may appear in any dictionary order and may refer forward to other definitions in the same completed revision.

## Circuit nodes

`nodes` is an object mapping names to the following closed node schemas. Additional fields are invalid.

| Kind | Complete node object | Meaning |
|---|---|---|
| Constant | `{"kind":"const","value":true}` | The supplied JSON Boolean; `false` is also valid |
| Current-state input | `{"kind":"state","index":0}` | Current state's bit at that index |
| Successor-state input | `{"kind":"next","index":0}` | Successor state's bit at that index |
| Negation | `{"kind":"not","arg":"a"}` | Boolean negation of gate `a` |
| Conjunction | `{"kind":"and","left":"a","right":"b"}` | Both inputs true |
| Disjunction | `{"kind":"or","left":"a","right":"b"}` | At least one input true |
| Exclusive or | `{"kind":"xor","left":"a","right":"b"}` | Exactly one input true |
| Conditional | `{"kind":"ite","if":"c","then":"a","else":"b"}` | `a` when `c` is true, otherwise `b` |

All named references must exist, and the complete gate dependency graph must be acyclic, including unused nodes. Both conditional branches must be valid even when the condition is a constant. Indices are JSON integers in `[0,n)`; a JSON Boolean is not an integer for this schema.

The transition is designated by one gate name, `transition`. For current state `s` and successor state `t`, there is an edge `s -> t` exactly when this circuit root evaluates to true with `state=s` and `next=t`. This is a relation, so duplicate logical descriptions do not create multiple edges. The relation can be nondeterministic, empty, cyclic, or contain deadlocks and self-loops.

State predicate roots must have no `next` gate anywhere in their **syntactic transitive dependencies**. Boolean cancellation does not waive this rule. A transition root has no such restriction. All inputs are evaluated simultaneously.

## Formula nodes

`formulas` is an object mapping names to the following closed schemas. Formula references refer to formulas; the `node` field of `pred` refers to a circuit gate. The complete formula dependency graph must be acyclic, including unused formulas. Formula results are sets of states, and every formula can be reused as a dependency of any later formula.

| Kind | Complete formula object | Meaning |
|---|---|---|
| Predicate | `{"kind":"pred","node":"p"}` | States where circuit predicate `p` is true |
| Negation | `{"kind":"not","arg":"f"}` | Complement of `f` within all `2^n` states |
| Conjunction | `{"kind":"and","left":"f","right":"g"}` | Intersection |
| Disjunction | `{"kind":"or","left":"f","right":"g"}` | Union |
| Existential next | `{"kind":"ex","arg":"f"}` | At least one outgoing edge reaches a state in `f` |
| Universal next | `{"kind":"ax","arg":"f"}` | Every outgoing edge reaches a state in `f` |
| Existential until | `{"kind":"eu","stay":"p","goal":"q"}` | A finite path reaches `q`, with every earlier state in `p` |
| Existential forever | `{"kind":"eg","arg":"p"}` | An infinite path stays in `p` at every position |
| Fair existential forever | `{"kind":"feg","stay":"p","justice":["j1","j2"]}` | One infinite path stays in `p` and visits every listed justice set infinitely often |

Precisely, `eu(p,q)` holds at `s` if there is a finite sequence `s0,...,sk`, with `s0=s` and `k >= 0`, every consecutive pair an edge, `sk` in `q`, and `si` in `p` for all `i < k`. The last state need not be in `p`. The zero-edge path is allowed.

`eg(p)` requires an actual infinite sequence of edges. A deadlock does not acquire an implicit self-loop. Thus a deadlock satisfies `ax(f)` for every `f` but satisfies neither `ex(true)` nor `eg(true)`.

For `feg(p,[j1,...,jk])`, each listed set must occur at infinitely many positions on the **same** infinite path. It is insufficient for different paths to satisfy different justice sets. Justice sets need not hold simultaneously. Empty `justice` means exactly `eg(p)`. Repeated justice references are allowed. A justice formula may itself contain temporal operators. All nested formulas use the same model revision.

## Revision commands

### Create

```json
{"op":"create","revision":"r0","bits":3,"nodes":{"T":{"kind":"const","value":true}},"formulas":{"all":{"kind":"pred","node":"T"}},"transition":"T"}
```

The example creates the complete directed graph on eight states. A successful response is exactly:

```json
{"ok":true,"revision":"r0"}
```

`bits`, `nodes`, `formulas`, and `transition` are all required. The revision name must not already be live. Empty formula maps are allowed; the transition gate must exist.

### Derive

```json
{"op":"derive","revision":"r1","parent":"r0","patch":{"nodes":{"T":{"kind":"const","value":false}},"formulas":{},"transition":"T"}}
```

The child starts with the parent's complete gate and formula definitions, then applies the patch simultaneously. `patch` may contain any subset of `nodes`, `formulas`, and `transition`, including none. Gate/formula map entries add or replace complete definitions. A map value of JSON `null` removes that existing name; removing an absent name is an error. `transition`, when present, is the new transition-root name. A child has the same bit width as its parent.

Validate the entire resulting model after all patch entries have been applied, so a patch may remove a definition and all its users together or add mutually referencing definitions that become valid only as a whole. Cycles remain invalid. A failed derivation installs nothing and does not reserve the proposed name. Existing revisions retain their exact meanings. A successful response has the same shape as `create`, with the child name.

### Drop

```json
{"op":"drop","revision":"r0"}
```

Dropping removes exactly that live revision. Derived children remain valid and self-contained. The dropped name can be reused. A successful response is `{"ok":true,"revision":"r0"}`.

## Query commands and exact result operations

```json
{"op":"query","revision":"r0","formula":"all","requests":[{"kind":"count"},{"kind":"rank","state":"101"},{"kind":"select","index":"5"}]}
```

`formula` is a defined formula name. `requests` is a nonempty array. Validate all request schemas before producing the response. Results have the same length and order as requests:

```json
{"ok":true,"results":[{"kind":"count","value":"8"},{"kind":"rank","value":"5"},{"kind":"select","value":"101"}]}
```

For a formula result `S`, request schemas and outputs are:

| Request | Meaning | JSON type of `value` |
|---|---|---|
| `{"kind":"count"}` | Cardinality of `S` | Canonical decimal string |
| `{"kind":"contains","state":"010"}` | Membership in `S` | Boolean |
| `{"kind":"rank","state":"010"}` | Number of members of `S` strictly less than the given state, whether or not that state belongs to `S` | Canonical decimal string |
| `{"kind":"select","index":"2"}` | Zero-based member at that rank, or null if index is at least the cardinality | State string or JSON null |
| `{"kind":"prefix","prefix":"01"}` | Number of members of `S` beginning with that prefix | Canonical decimal string |

A full state contains exactly `n` binary characters. A prefix contains between zero and `n` binary characters; the empty prefix counts all of `S`. An input index is a string of at most 256 ASCII digits matching `0` or a nonzero first digit followed by zero or more digits. Negative signs, plus signs, leading zeroes, spaces, and numeric JSON values are invalid indices. An otherwise valid, arbitrarily large index is handled as out of range, without wrapping.

Counts and ranks must be exact. They can exceed `2^64` and `2^53`. Output decimal strings use no leading zeroes, except for `"0"` itself. Output Booleans must be JSON `true` or `false`; numbers `1` and `0` are not substitutes.

## Errors and atomicity

An error response is exactly `{"ok":false,"error":"CODE"}`. Errors do not terminate the process and do not change any revision. Continue with the next input line. Every object schema is closed: missing required fields, additional fields, wrong types, and unknown operation kinds are errors.

| Code | Condition |
|---|---|
| `E_JSON` | Malformed JSON, duplicate object keys, nonstandard `NaN`/infinity constants, or a blank line |
| `E_SCHEMA` | Valid JSON with an invalid command/node/formula/request shape or type, an invalid name, or an unknown kind |
| `E_RANGE` | Integer bit width/index outside its allowed range; malformed state/prefix contents or lengths; malformed decimal index contents or length |
| `E_EXISTS` | A proposed revision name is already live |
| `E_MISSING` | A required parent/revision does not exist |
| `E_REFERENCE` | Missing named circuit/formula dependency or root, missing queried formula, or removal of an absent definition |
| `E_CYCLE` | A gate or formula dependency cycle |
| `E_STATE` | A predicate's syntactic dependencies contain a successor-state input |
| `E_LIMIT` | A listed collection-size or live-revision limit is exceeded |

Malformed JSON is detected before command validation. A valid JSON non-object is `E_SCHEMA`. The evaluation corpus isolates error causes; it does not score the order of reporting unrelated simultaneous faults. The supplied validator provides one consistent implementation.

## Limits and public evaluation envelope

Schema limits apply to every revision and command:

| Item | Limit |
|---|---:|
| State bits | 1–80 |
| Named circuit gates in one revision | 4,096 |
| Named formula nodes in one revision | 256 |
| Justice entries in one formula | 16 |
| Live revisions | 128 |
| Result requests in one query | 1–64 |
| Decimal selection-index length | 256 digits |

Evaluation streams contain at most 4,096 commands, each at most 2 MiB, and fit within the output limit below. General syntax does not imply that every conceivable 80-bit circuit must fit a fixed runtime. The timed input families are public and bounded:

1. Arbitrary small Boolean circuits and nested formulas produced by `random_model(seed)` in `workloads.py`, plus complete graph-based semantic examples of up to 16 states. The random constructor uses 1–5 state bits. These cases include arbitrary branching, deadlocks, self-loops, reused expressions, and malformed commands that test validation and atomicity.
2. `counter(bits,tags,seed)`, with 2–80 total state bits, 0–4 frozen tag bits, and at least two data bits. Tag values identify separate components. Data transitions follow the generated increment circuit; selected tag components wrap and others terminate. The constructor applies seeded bit complements, coordinate permutations within adjacent groups of four, and equivalent Boolean wrappers. Its formulas are included in the source. Terminating data paths can have `2^(bits-tags)-1` edges.
3. `scramble(command,seed)` applied to a generated counter. This bijectively renames gate/formula identifiers, shuffles map insertion order, and introduces equivalent Boolean and formula wrappers. Semantic coordinate order is unchanged. Maximum-size versions of this transformation are part of evaluation.
4. Immutable branches formed from those models by changing the designated wrap condition to true/false, changing the designated justice predicate to false, or making an empty copy; querying old and new branches in alternating order; dropping a parent; and querying its surviving children. Small arbitrary models also receive transition-root replacements and invalid patches.

Seeds, supported widths, permitted tag counts, names, request values, and operation order may vary within these constructors and transformations. Formula results may be queried by any of the five result operations. No unannounced family of large arbitrary circuits or unrestricted recursive logical formulas is a timed requirement. An implementation that is correct beyond this envelope is welcome.

A timed small-state group contains at most 80 random base models, processed serially with their children and then dropped. A timed large-state group contains one generated base model, at most three derived branches of the kinds above, and at most 128 formula-query commands. The 128-live-revision schema limit can also be checked using models with constant roots; it does not authorize a timed group containing 128 unrelated maximum-size counter models. Collection limits are schema limits, and these group profiles are the workload limits.

The evaluator uses Linux with Python 3.11+, one fresh process per test group, and these externally enforced limits:

| Resource | Limit and interpretation |
|---|---|
| CPU time | 30 seconds of process CPU time per group; hard termination at 31 seconds |
| Address space | 1,536 MiB of virtual address space, including interpreter and all allocations; this is not an RSS quota |
| Standard output/error file size | 64 MiB per output file |
| Wall watchdog | 180 seconds; expiry is classified as an infrastructure/inconclusive result, not a model failure |

The CPU limit has substantial margin over the measured complete reference on the published largest families. Before grading, the evaluator runs a fixed reference control, records CPU/wall time, peak RSS and machine metadata, and refuses to produce a model-failure judgment if the control fails or exceeds its published 5-second CPU threshold. Peak RSS is measured and reported separately from the address-space limit. There are no gates on internal cache counts, allocation counts, or chosen representation.

## Running the public materials

```bash
python public_tests.py
python workloads.py --bits 80 --tags 4 --seed 5 --scramble > large.jsonl
python main.py < large.jsonl
```

The public semantic fixture includes a state that can choose a red-only cycle or a blue-only cycle, a separate cycle that visits red and blue in turn, self-loops, deadlocks, and immutable child revisions. It checks all five result operations and exact boundary cases. Passing it establishes small-state behavior, not completion of the scale requirements.
