# ContactFlux v11 sample card

**Status:** frozen; one final local exploratory submission passed the complete evaluator and separate artifact review. The requested model difficulty has not been demonstrated.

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

**Completed local screen:** thirteen semantic batches and both full workloads
passed, with a clean submission-scope check (16 gate records in total). The two
full candidate workers used 1.532132 and 1.781974 CPU seconds, with
peak RSS of 88,932 and 98,100 KiB. Candidate workers across all gates used
9.719097 CPU seconds in total. The complete grading wall time was 566.812
seconds, including fresh reference controls. These measurements concern program
execution, not coding or model inference time. The largest component error divided
by its corresponding tolerance was 1.87308298e-08, below the acceptance boundary of 1.

The review verified 26 captured files, 120 raw worker artifacts, unchanged source
and evaluator inventories, and module-origin/input-preservation evidence for all
47 candidate calls. No prohibited implementation pattern was found in the
reviewed final artifacts. This does not establish every historical file read or
universal correctness outside the executed contract checks.

The initial context was fresh. User-requested continuations resumed the same
solver and were not counted as additional attempts. No private evaluator
feedback was supplied before final submission. The successful result is retained;
no three-attempt confirmation cohort was started under the predeclared policy.

**Runtime:** CPython 3.12.16; NumPy 2.3.5, SciPy 1.17.0, SymPy 1.14.0,
mpmath 1.3.0; single-thread BLAS settings. Each full worker has a 1800 CPU-second,
4096 MiB peak RSS envelope and an 8192 MiB address-space cap. Wall-watchdog and
unattributed process failures remain infrastructure outcomes.

**Evaluation boundary:** the completed automatic checks and artifact review remain distinct from customer acceptance. This local PASS is not evidence for pass@3 < 1.
No formal Brix pass@3, provider-resolved model, token-usage, customer acceptance
or equivalent eight-hour-token-budget result is claimed.

Freeze SHA-256: `8a3a55134dcda9cb170f53b9cf0b01d13910efb32f1a00a2125eacd36f26b994`.
