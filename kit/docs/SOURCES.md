# Public sources checked 2026-12-01

Only primary public materials are used for the FrontierCode discussion.
The local pilot results come from the bundled executable code and JSON evidence.

| ID | Source | What it supports |
|---|---|---|
| S1 | https://cognition.com/blog/frontier-code | 2026-06-08 introduction; mergeability; blocker/weighted scoring; jsonschema logging example; adversarial verifier calibration. |
| S2 | https://cognition.com/blog/frontier-code-1.1 | 2026-07-07 revision; 75 overly strict blockers demoted; documentation use distinguished from finding task solutions. |
| S3 | https://cognition.com/blog/frontier-code-2.0 | 2026-10-27 revision; MSW cleanup and PostHog public-interface cases; broader engineering scope. |
| S4 | https://cognition.com/frontiercode | 132 tasks in 2.0; version history and 2026-11-11 scanner revision. |
| S5 | https://pypi.org/project/anytree/2.13.0/ | Published anytree 2.13.0 distribution and project provenance links. |
| S6 | https://peps.python.org/pep-0479/ | StopIteration escaping a generator becomes RuntimeError; ordinary non-generator calls have different semantics. |

The anytree package retains its Apache-2.0 license in candidate/LICENSE.
candidate/PROVENANCE.md documents the distribution/runtime version-string
discrepancy without changing the shipped bytes. upstream_audit/ records the
historically pinned release commit and all 108 local blob identities. This
turn verified those local identities; the tag API could not be retrieved by
the web tool, so no new online tag-verification claim is made.

This is an original task on a published source snapshot, not an upstream issue
reproduction, authorized customer project, official FrontierCode task, or
maintainer-approved patch. No private FrontierCode task set was obtained.

## Local evidence map

- Eight calibration outcomes and fresh C: validation/release_run/summary.json.
- All per-probe results: validation/release_run/*.json.
- Three adversarial false positives under the old checker: validation/audit_snapshot/.
- Prospective protocol hashes: validation/trial_C_freeze.json.
- Fresh C original-criterion results: runs/C/frozen_v1.json and frozen_v1_1.json.
- Paired 128-sibling demonstration: validation/read_ahead_results.json.
- Full upstream replay: upstream_audit/current_results.json.
- New tests transferred to original source: per-submission v3 JSON,
  new_test_transfer_to_original; original public IDs excluded.

Historical v1 scores are preserved rather than rewritten. Calibration controls
are deliberately constructed failures, not independent model attempts.
