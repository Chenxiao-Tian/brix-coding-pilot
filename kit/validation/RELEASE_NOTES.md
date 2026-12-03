# Release v3 - 2026-12-01

## Changes to evaluation

- Kept the original task, all candidate runtime bytes, public tests, historical
  patches and original rubric/results unchanged.
- Added 17 behavioral probes, combining the former supplemental contracts
  with the independent audit's 14 probes. Renderer consumption is bounded
  by at most one sibling lookahead rather than requiring an exact count.
- Made the frozen public suite and submitted suite explicit parts of B8.
  Text changes in tests are recorded, but meaningful regression coverage
  still requires E3. The reference and B have actual successful new tests.
- Preserved root-stop StopIteration as an unscored diagnostic, and clarified
  that lazy traversal changes the old postorder batching of stop callbacks.
- Added fresh-process test transfer, excluding original public test IDs,
  with per-test exceptions and explicit limits for edits under the same ID.
- Added machine-readable status/exit handling. Missing input: NOT_GRADED/2.
  A successfully applied artifact with syntax/import errors: FAIL/1.

## Closing the release review findings

`release_review.md` records the independent review before the last fixes.
Its missing-file and syntax-classification findings are closed by moving
input hashing into the guarded phase and adding compilation/import checks.
`release_run/summary.json` includes executable protocol checks confirming both.
The B8 wording was narrowed and skipped/expected-failure counts remain visible.

## Current evidence

Eight calibration fixtures match their expected decisions; the two protocol
checks pass. Fresh trial C is evaluated separately and fails the already
frozen renderer lookahead contract despite 19 successful self-tests.
Original, reference v2 and C each pass 163 upstream tests and 880 frozen
example statements (720 runtime plus 160 separate docs).

All local reports identify exact patch, rubric and verifier bytes. Audit-stage
files in audit_snapshot/ use 14 probes; the current runner uses 17. The old
README is preserved under docs/README_zh_v2.md as historical documentation.

## Remaining external acceptance

No upstream maintainer signoff, customer purchase decision, cross-model
difficulty claim or measured unit-economics claim is asserted. The trial's
scope and independence limitations are in runs/C/PROTOCOL.md. A production
service for untrusted submissions requires a separate execution boundary.
