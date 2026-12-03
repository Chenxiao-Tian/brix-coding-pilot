# Formal model-run protocol · prepared, not executed

This document makes the next run concrete. No row below is a completed model attempt. The current release establishes task and reviewer reproducibility; difficulty remains uncalibrated.

## Freeze before running

Record the exact Candidate ZIP hash, task hash, grader/worker/rubric hashes, target model identifiers and provider versions, agent harness revision, system/user prompts, tool permissions, reasoning setting, temperature/seed where supported, time/token/cost budgets, repeat count, and stopping rules. Record unavailable parameters explicitly as unavailable. Select models and budgets with Brix; do not infer them from the historical filenames.

Use only the candidate directory in the solver environment. Do not expose the Review ZIP, reference patch, private checks, previous model attempts, this chat, or audit logs. Keep solver and evaluator storage separate. Run each attempt on a fresh snapshot in an independently tested isolated environment. Test its filesystem/network controls before labeling a run blind or sandboxed. This release's local evaluator is not that isolation boundary.

## Capture each attempt

Save the actual prompt and permitted context, complete tool/action trajectory, timestamps, raw final patch including new files, process exits, evaluator JSON, hashes, and measured token/cost counters if the provider supplies them. Do not substitute reconstructed dialogue for a trajectory. Do not request private model chain-of-thought; retain observable messages, commands and outputs.

The evaluator must run out of band after the patch is frozen. Preserve automatic and manual results separately. PASS requires the agreed automatic gates and a resolved E1–E4 review; a positive final score cannot be inferred from old raw points. An evaluator timeout, unavailable dependency, patch-protocol error or platform failure must be recorded separately from a task failure, with a documented rerun rule.

## Analyze without overclaiming

Report observed counts and denominator for each model/setting, including invalid and NOT_GRADED attempts. Report repeated trials individually before aggregating. A small convenience sample is not a stable population pass rate. Use source/trace-backed failure categories such as deep recursion, eager reads, callback semantics, exception suppression, compatibility, missing effective tests or scope. Preserve successful alternative solutions; do not force reference-text matching.

If reviewers discover an ambiguous requirement or verifier error, freeze the old verdict, version the correction, and rerun every affected submitted artifact. Historical reruns remain retrospective. Update the task and grader together before new trials. Do not tune private tests to reject one observed solution without a public contractual reason.

## Decisions needed from Brix

1. Receiving format and mandatory environment/harness version; whether this batch accepts a technical pilot before formal model calibration.
2. Target models, attempts per configuration, allowed tools/network and measured budget limits.
3. Acceptance threshold, named reviewer, rubric dispute procedure and any source-use terms beyond the attached upstream license.

Only after these are fixed can this sample support a customer-specific difficulty or batch-readiness claim.
