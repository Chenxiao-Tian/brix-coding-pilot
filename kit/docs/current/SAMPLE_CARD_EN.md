# Streaming trees: executable coding sample

**Task:** `brix-anytree-streaming-001` · **Version:** 4.0 · **Contributor:** Chenxiao · **Date:** 03 December 2026

## Task

Repair depth-first traversal, search and text rendering in the fixed anytree 2.13.0 runtime snapshot. Deep hierarchies must work beyond Python's recursion limit while preserving node identity, ordering, filtering versus pruning, depth conventions and rendering output. One-shot child streams must be read incrementally. Retained traversal bookkeeping must follow the active path.

The public brief defines default/builtin `list` rendering as streaming, preserves custom transforms and permits demand-driven postorder callbacks. Solvers submit a Git patch, executable regression tests and a short handoff.

## Package and replay

The Candidate Bundle contains the brief, original runtime, public reproductions and provenance. The separate Review Kit adds reference patches, versioned acceptance rules, evaluators, raw evidence and review notes. Keep reviewer material out of future solver environments.

From the extracted Review Kit root:

```sh
python3 -B review.py --output-dir ../brix_review_results
```

Use Python 3.12, Git and an empty output directory. Default review needs only the standard library and no network. Optional full-upstream dependencies are pinned in the README. Linux / Python 3.12.16 was measured.

## Observed evidence

- **Reference:** B1–B9 passed; all nine submitted tests executed successfully. Of seven added tests transferred to the original, five exposed target-related failures and two preserved compatible behavior.
- **Compatibility:** Original, reference v2 and historical C each passed 163 upstream pytest cases, 720 source doctest examples and 160 documentation examples, counted separately.
- **Review controls:** Reference v2 and historical B each passed 15 additional checks. All 22 authored grader controls matched expected classifications. Eight historical calibration controls and C have versioned, retrospective replay records.
- **Observable distinction:** With 128 lazy siblings, the first child row required two reads in reference v2 versus all 128 in C. Both read zero after the root row. C passed its 19 submitted tests but failed the streaming gate.
- **Provenance:** All 33 runtime files plus LICENSE and METADATA matched the official PyPI wheel byte for byte; all 37 hashed RECORD entries verified.

## Interpretation and next decision

This is an independently authored pilot informed by public FrontierCode methodology. Target-model difficulty is uncalibrated. Historical attempts lacked controlled access isolation; finite controls are not model pass rates or asymptotic proofs. AI-assisted authorship, testing and review are disclosed. Automatic PASS leaves E1–E4 and Alex's human acceptance pending.

The local harness is for trusted fixtures and is not a security sandbox. Upstream Apache-2.0 attribution is retained; original pilot commercial terms require agreement. No official benchmark, upstream or customer endorsement is claimed.

Alex can reproduce the reference and review relevance, complexity, scope, tests and maintainability. Then agree the receiving format, target models and run budget before formal calibration.

Evidence and review notes: `evidence/`, `validation/`, `docs/current/REVIEW_DECISIONS_CN.md`. Source: [official PyPI release](https://pypi.org/project/anytree/2.13.0/).
