# Frozen exact fixed-cardinality subset-sum candidate

Task: `brix-fixed-cardinality-subset-sum-v1.0`.

The downloaded archive contains `candidate/TASK.md`, `candidate/instance.json`,
the complete supplied SymPy library, mpmath runtime and public exact checker.
The private reference witness and full review evidence are supplied separately.

## Runtime prerequisites and generic use

The included generic launcher expects Linux x86-64, Python 3.12,
`/usr/bin/bwrap` (bubblewrap), and the standard Linux filesystem/mount layout
used by the recorded environment. `capsule/deny_network` is a compiled x86-64
helper; its source is included. Preserve its executable bit after extraction.
This archive supplies solver input and a generic launcher. It does not include
the registered historical fixed entry points, original attempt registry or
private evaluation runner, and is not a portable full-experiment replay image.

From the extracted archive root, the generic commands are:

```sh
python3 capsule/launch.py --candidate candidate --read-only-project --timeout 30 -- python3 -I -S runtime/python.py runtime/preflight.py
python3 capsule/launch.py --candidate candidate --read-only-project --timeout 60 -- python3 -I -S runtime/python.py check_answer.py answer.json
```

The initial null answer is intentionally unsolved. All public mathematical
conditions and original integers must remain unchanged in a new evaluation.
The separately supplied full review kit includes evidence-replay instructions;
it does not export a complete model API transcript or promise identical
stochastic model behavior on rerun.

## Original archive identity and mode-only erratum

The canonical Candidate ZIP remains unchanged, SHA-256:
`9ea0a8dfe8e86ec667a941326893e15d982d841c1d5af58e20db284920f65c69`.
For the extra explanatory `RUNNING_CANDIDATE.md` entry inside that ZIP,
`ARCHIVE_MANIFEST.json` declares mode 0644 while the ZIP external attributes
store 0600. Its content, size and SHA-256 match. All 1,665 candidate files
and 3 capsule files match their recorded bytes and modes. This documentation
metadata discrepancy does not alter the task, runtime, checker or any trial.

This expanded repository runbook is a publication revision, not a claim to be
byte-identical to the shorter explanatory entry inside the unchanged ZIP.
See [the machine-readable erratum](results/CANDIDATE_ARCHIVE_ERRATUM.json).
