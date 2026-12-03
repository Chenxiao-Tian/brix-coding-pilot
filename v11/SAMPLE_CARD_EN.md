# ContactFlux v11 sample card

**Status:** frozen, author engineering validation complete; one fresh independent exploratory screen is now running, with no score yet.

Implement `contactflux.solve(problem)` from the 12-file Candidate archive.
The task combines physically integrated old/new moving-mesh transfer, connected
continuous P1 vector states, convex quartic strain energy, local polyhedral
contact, complete time history, and right first/parabolic second variations.
The requested outputs are state trajectories and a physical tracking objective.

The public contract fixes the complete supported input domain, schema,
component tolerances, invalid-input rules, repeated-call/input-immutability
behavior, editable source scope and two full performance inputs. No arbitrary
larger private performance family is used. All correct general methods,
including numerical differentiation, are allowed.

**Reference evidence:** 13 semantic batches and both full workloads pass the
final evaluator; source and evaluator inventories are unchanged. Sixteen
incorrect algorithm controls are rejected. Seventeen evaluator protocol
controls pass. Exact second-state output bounds reproduce the recorded data,
including output-to-repair displacement; independent geometry diagnostics are
retained separately from the author-code-sharing exact certificates.

**Runtime:** CPython 3.12.16; NumPy 2.3.5, SciPy 1.17.0, SymPy 1.14.0,
mpmath 1.3.0; single-thread BLAS settings. Each full worker has a 1800 CPU-second,
4096 MiB peak RSS envelope and an 8192 MiB address-space cap. Wall-watchdog and
unattributed process failures remain infrastructure outcomes.

**Evaluation boundary:** automatic checks are followed by integrity review.
No formal Brix pass@3, provider-resolved model, token-usage, customer acceptance
or equivalent eight-hour-token-budget result is claimed.

Freeze SHA-256: `8a3a55134dcda9cb170f53b9cf0b01d13910efb32f1a00a2125eacd36f26b994`.
