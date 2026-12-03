# Brix coding pilot: v9 review cards

These are original benchmark candidates prepared for review. They are not
claimed to be official FrontierCode tasks or accepted Brix/Google data.
The frozen candidate contracts define acceptance. Model outcomes are recorded
separately for each task, revision and cohort; reference runs and intentionally
incorrect controls are engineering evidence, not model attempts.

## PatchFlux-N v9.1

**Task ID:** `patchflux-n-v9.1`  
**Domain:** nonlinear mixed finite-element inverse problems.  
**Candidate export:** `Brix_PatchFlux_N_v9_1_Candidate.zip` or `.tar.gz`.

Implement the complete API in the candidate's `patchflux/` package. The task
couples a nonlinear Darcy–Forchheimer state, material and geometry parameters,
nonconforming interfaces, varying polynomial degrees and cell orientations,
physical boundary conditions, observations, a scalar loss, a full gradient and
joint Hessian–vector products. Numerical tolerances and consistency conditions
are stated explicitly in `TASK.md`. Any method meeting those conditions and
the resource limits is allowed.

**Runtime:** Python 3.12, NumPy 2.3.5 and SciPy 1.17.0. The supplied dependency
file pins the versions. The submission's process budget is 120 CPU seconds,
3,072 MiB peak RSS and a 6,144 MiB address-space guard for each complete input.
The execution budget is separate from the coding agent's reasoning/token
budget.

**Engineering evidence:** the corrected reference passes a full 28-gate run,
including 25 independent numerical oracle groups / 50 calls and three complete
resource workloads. The public suite contains nine test methods. Twelve
hash-verified historical outputs from substantive incorrect algorithms were
replayed through the corrected acceptance path and remained rejected.
The three reference processes used 6.701166, 9.406481 and 14.278519 CPU seconds;
peak RSS was 298928, 630188 and 960748 KiB respectively.

**Revision disclosure:** v9.1 repairs an acceptance-contract mismatch. An
additional aggregate HVP symmetry threshold is now diagnostic only, while
pressure-integral, gauge and balance consistency thresholds are explicit.
The original v9 screen was interrupted before private grading and is retained
as an invalid setup, not a failed model attempt. The correction itself is not
evidence of increased difficulty.

**Frozen manifest SHA-256:**
`50c5fbe7b7c7f13c9ba9be140feaa61accc9e1615d7036d7916ba8a97ab51e9c`.
The manifest pins the candidate, reference and evaluator files.

**Observed local screening:** one fresh final submission passed all 28
numerical/resource gates and the separate scope check on this exact freeze.
The three complete inputs used 0.719084, 0.758028 and 1.497619 process CPU
seconds, with peak RSS 78768, 95040 and 137884 KiB. Independent source review
found no prohibited implementation pattern. This successful screen is retained;
the task has not demonstrated the requested difficulty. The review does not
establish historical file-access compliance or enforced isolation. Detailed
results and source-review records are provided separately in the private review
bundle.

## StrataGame v9

**Task ID:** `stratagame-v9`  
**Domain:** exact two-player max-parity game synthesis.  
**Candidate export:** `Brix_StrataGame_v9_Candidate.zip` or `.tar.gz`.  
**Frozen at:** 2026-12-03 09:24:56 UTC.  
**Frozen manifest SHA-256:**
`3ba945262203fe84bff67a766411b8888605337da997414868af90cf0d6afaed`.
The manifest pins the candidate, reference and evaluator files. One fresh
screen launched at 2026-12-03 09:25:17 UTC; its final submission was captured
at 09:54:52 UTC and passed all 35 private batches/cases and ten public tests.
Source and artifact review found no violation. The 24-bit case used 62.915706
process CPU seconds and 1,160,932 KiB peak RSS; its separate checker used
215.427457 CPU seconds. This successful screen is retained and does not
demonstrate the requested difficulty. Historical access and isolation remain
unverified. This result is distinct from the reference evidence below.

Implement `stratagame.solve(problem)` using the Python 3.12 standard library.
Boolean circuits specify the active states, owner, priority, enabled actions
and simultaneous state updates. Return both exact winning regions, a uniform
positional winning policy for each player and exact subset cardinalities and
numerical minima. The output is an ordered decision-DAG certificate; all
correct policies and all conforming serializations are accepted.

The public qualification profile combines 64/80/96-bit encoded arenas with
20- and 24-bit coupled-register arenas. The latter use genuine feedback:
request bits affect ownership, priorities, guards and next controller state,
while actions update the request register. The original high-width arenas
admit small strategic quotients; their nominal `2**bits` size is not presented
as irreducible game-solving complexity.

The validated 24-bit development case has 16,777,216 states. Recorded
same-controller winner-flip witnesses show that each of its 19 request bits
can affect the winner. These facts do not prove a lower bound on the smallest
strategic quotient or on model success.

Reference policies are checked through an independent recurrent-priority
verifier, with a separate small explicit oracle and exhaustive certificate
controls. A policy that stays within the correct winning set but permits a
losing recurrent cycle is rejected. Alternative correct policies are accepted.

**Engineering evidence:** 35 validation batches/cases passed, covering 1,630
valid small inputs, 42 invalid inputs and eight full inputs; all ten public
test methods passed. The complete 24-bit reference process used 244.658272
CPU seconds and 2,592,784 KiB peak RSS; the separate checker used 223.250781
CPU seconds. These are author/reference validation results, not model attempts
or evidence that the requested difficulty has been reached.

The current public resource contract uses 120 process CPU seconds / 3,072 MiB
RSS for small batches and the first three full families, and 1,200 CPU seconds
/ 6,144 MiB RSS for coupled-register full cases. It restricts performance
qualification to the public profiles; arbitrary structurally valid 96-bit
circuits are not promised to fit these bounds. The mathematical semantics
remain unchanged outside the timed profiles.

[PatchFlux-T v10](../v10/README.md) also has one successful fresh final screen,
with complete grading and source review. No difficulty qualification is claimed.

## Review and calibration boundary

Candidate ZIP and tar exports are actually extracted and compared file by
file against their freeze manifests. Reviewers receive a separate private
bundle containing references, evaluators, raw results, source controls and
source-review records. A fresh solver receives only the candidate export.

Existing local screens requested the `gpt-6.2-astra` option with `max` reasoning,
a new context and no artificially short coding deadline. Their protocols
prohibit private evaluator feedback before the final submission. The actual provider deployment,
token usage, Brix runner and “8-hour token budget” equivalence remain
unconfirmed. Shared-filesystem instructional boundaries are not enforced
isolation. Formal Brix `pass@3` is therefore not claimed.

When a separate confirmation stage is warranted, the selected local policy is
three independent fresh attempts on the same unchanged freeze, requesting
gpt-6.2-astra/max with the same tools and an eight-hour (28,800-second) coding
wall-clock ceiling per attempt. This is a prospective local convention; it
does not change existing screens or claim equivalence to Brix's ambiguous
token-budget label. All outcomes are retained.
For standard per-task pass@3 with exactly three valid attempts, any success
gives an observed value of 1; three failures give 0. Different tasks, versions,
invalid setups and selected failures are never pooled into that statistic.

## Historical protocol clarification

The [worker erratum](HISTORICAL_WORKER_ERRATUM.md) records a narrow direct recheck of 50 existing calls, including 23 malformed calls. Every call preserved exact input types and values, all malformed calls raised ValueError inside solve, and submission hashes were unchanged. The historical PatchFlux-N v9.1 PASS is retained; this is not another model attempt or full grade.
