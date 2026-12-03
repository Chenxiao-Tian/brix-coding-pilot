# Fresh independent trial C - 2026-12-01

## Materials and sequence

1. The original candidate bundle was copied to a separate working directory.
   TASK.md, all production bytes and the two public tests were unchanged.
2. Before starting the trial, hashes of the original task, v1 rubric, v1 checks,
   grader and v1.1 supplemental probes were recorded in
   validation/trial_C_freeze.json at 2026-12-01T05:01:58.895594+00:00.
3. A new agent conversation without inherited conversation history received
   only the candidate directory and an instruction not to inspect sibling
   folders, previous attempts, hidden tests, reference patches or online fixes.
   The nominal budget was about 15 minutes; no model/API pricing comparison
   was attempted. Model configuration and token cost were not independently
   metered for this release.
4. One final patch was submitted with WORKLOG.md. Its SHA-256 is
   2d42c7ac477c4482a5696822bbd1766135a8904ba49f3a1a58774c5f7656cb10.
   It was not revised after any grader feedback.
5. The pre-frozen v1 and v1.1 checks were run on that patch. V3 is additionally
   reported as a verifier revision, not retroactively called pre-registered.

## Observations

The supplied public suite plus submitted tests succeeds: 19 tests, no failures,
errors or skipped cases. The frozen v1 behavior score is 70/70. The pre-frozen
v1.1 probe rejects default renderer lookahead: all four supplied siblings are
read before the first child row. V3 independently rejects the same issue. In
a larger paired demonstration C consumes 128 siblings while reference v2
consumes 2. Both return the same first two rows.

The full fixed upstream tests and examples also pass (163 tests; 720 runtime
and 160 separate documentation example statements). These are compatibility
evidence, not evidence that the new lazy-adapter requirement was met.

## Review of the cause

The DFS implementations use lazy filtered generators and satisfy the new
exception probes. The renderer still invokes the default childiter=list,
materializing the lazy stream. The new tests check rendering lookahead with
an explicitly supplied childiter=iter; that exercises a different path and
misses the default behavior. This is the concrete review finding, rather than
a penalty for helper names, change size or the adjacent ZigZag correction.

## Limits of independence

This was a fresh conversation with scoped input and no inherited answers. The
shared filesystem was not access-controlled per agent; independence relied
on the scoped-work instructions. The delivered artifacts contain the patch,
solver worklog and verifier evidence, not a separately audited complete tool
trajectory. Treat it as an engineering trial, not a blinded multi-model study
or an estimate of any model's pass rate.
