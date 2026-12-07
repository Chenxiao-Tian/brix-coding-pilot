# Quality rubric and verification map

This rubric describes the fixed graph search task. Outcome fields remain
in the separate final adjudication; checks below do not count as solver
attempts.

| Criterion | Exact requirement | Evidence / verification |
|---|---|---|
| Definite target | At least 32 distinct vertices, every pair adjacent | Frozen `public/TASK.md` and `instance.json` |
| Complete input | The entire 16,384 by 16,384 adjacency matrix is present | `graph.bin`, exact 33,554,432-byte length, SHA-256 |
| Known satisfiable | At least one valid 32-set exists | Private retained witness and independent exact verification |
| Transparent reference provenance | Do not call retained construction knowledge a public-only solve | `private/construction.json`, reference certificate |
| Answer-neutral verification | Any valid clique is accepted; no expected-list equality | Public byte-address checker and independent NumPy checker |
| Exactness | Every required edge is 1; no numerical tolerance | 496 pairs for a 32-set; all pairs for larger submissions |
| Format fairness | Unambiguous equivalent outputs receive mathematical review | Frozen task and final representation scan/reviews |
| False-positive controls | Reject missing edges, too few or duplicate vertices, invalid IDs | 35 construction/reader/control groups, including 4,096 finite subsets |
| Alternative-correct controls | Accept other correct sets, larger cliques, and one-based form | Exhaustive small complete/random graph controls and reference variants |
| Input immutability | Formal attempts receive the same frozen bytes | `FREEZE.json`, per-attempt identity and final audit |
| Independent contexts | Three fresh contexts with no constructor or peer context | Dispatch receipts, `fork_turns=none`, separate attempt workspaces |
| Scoped local execution | Mount only public input, own work, ordinary runtime paths | Frozen command controller and preflight execution |
| Equal original budget | Each trial has its own unreset 3,600-second deadline | Per-attempt activation records and command receipts |
| Ordinary computation tools | Standard Python, NumPy, SciPy, SymPy, C++ compiler | Actual environment metadata and successful preflight imports/build-tool check |
| Trace retention | Keep each command, start/end, exit status, both streams, hashes | Per-attempt `logs/` and seal files |
| Termination accounting | Timeout/signal events close receipts when catchable | Controller validation; uncaught host kills would remain separate gaps |
| Failure attribution | Infrastructure errors alone do not count as mathematical failure | Final independent reviews and adjudication |
| No selection after outcome | Generate one instance, freeze it before solving | Constructor timestamps and one-draw provenance |
| Honest scope | Internal outcomes do not imply universal hardness or client certification | Result report and `formal_customer_pass_at_3 = null` |

## Limits to preserve in any handoff

The command filesystem is scoped. The full model API trajectory, backend
model identity, and all non-command model tools are not independently
attested. CPU affinities are assigned, but exclusive host hardware and
reserved memory are not guaranteed. These constraints are part of the
recorded internal evaluation.

The Brix TB Science vendor brief requires four official-harness runs and
a qualifying scientific workflow. This package documents the user's
current three-attempt internal criterion. It should not be relabeled as
a completed four-run customer submission without those additional facts.
