# Manual acceptance record - protocol 3.0

Reviewer name / relevant repository experience:

Patch SHA-256:

Automatic report path and SHA-256:

Review date:

The automatic report must show PASS before assigning a positive local
composite. Review actual behavior and the diff; do not compare text with the
reference solution. A failure of an automatic gate needs a concrete appeal
or a versioned verifier fix, not an undocumented exception.

| Item | Evidence to record | Yes / No / unresolved | Comment |
|---|---|---|---|
| E1: active-path state (8) | Identify per-level state and retained references; distinguish necessary output/caller collections from new width/depth-dependent buffers. | | |
| E2: justified scope and API compatibility (7) | Explain every material production change; identify public names/parameters/behaviors affected; verify related regressions. | | |
| E3: effective regression tests (8) | Name a new/changed defect test and a compatibility case. Record baseline vs patched outcome and failure cause. Public tests alone, imports failing, or all tests skipped do not qualify. | | |
| E4: maintainable implementation (7) | Trace preorder entry, postorder exit, last-sibling prefix state and exception boundaries; note avoidable complexity. | | |

Decision: accept / request changes / needs adjudication.

Blocking reasons with reproducible evidence:

Any disputed verifier requirement and why:

Local composite, only if all automatic gates pass and E1-E4 are resolved:
70 + awarded editorial points = ____ / 100.

This record is an assessment by the named reviewer. It is not an upstream
maintainer's endorsement unless that maintainer actually performs the review.
