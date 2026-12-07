# MinRank Candidate ZIP: download and restore

The original public candidate ZIP is distributed as six parts in `../large_files/`. Download the complete `minrank-v1/` directory, retaining its directory structure. From `minrank-v1/`, run:

```bash
python3 restore_artifacts.py
```

The script uses only the Python standard library. It verifies every part before writing, then checks the restored file size and SHA-256. A valid existing ZIP is reused. The result is:

- Path: `downloads/Brix_MinRank_Candidate_v1_0_20261207.zip`
- Size: **47,699,393 bytes**
- SHA-256: `7feef8c32233f771760ec322f438c8f9bb4eb90eff35eca87174216174bc1f97`
- Parts: five at 8,388,608 bytes and one at 5,756,353 bytes

[ARTIFACT_PARTS.json](../ARTIFACT_PARTS.json) records every part's path, size and hash. [DELIVERY_CHECK.json](../DELIVERY_CHECK.json) records the local reconstruction check. [SHA256SUMS.txt](SHA256SUMS.txt) retains the original ZIP checksum; the [directory-level checksums](../SHA256SUMS.txt) cover the actual publishable files, including all six parts. The restored ZIP is ignored by Git.

The ZIP is byte-for-byte identical to the original candidate archive. Its frozen problem, checker, instance and offline dependencies are unchanged. This transport preparation is not a new solver attempt or evidence that a remote upload has completed.

After extraction, the original archive's instructions below apply from its extracted root. For a new blind solve, supply only that restored and extracted Candidate ZIP; other files in this repository contain completed-attempt results.

---

# Affine MinRank 128 — public candidate

The complete problem and all acceptance conditions are in candidate/TASK.md; a Chinese version is in candidate/TASK_CN.md. The public instance explicitly contains all513 matrices. Any valid witness is accepted; private construction values are absent.

Verify a proposed answer with Python3:

    python3 candidate/check_answer.py answer.json

The checker needs only the Python standard library. Bundled offline SAT/SMT packages are in dependencies; on compatible CPython3.12 Linux x86-64 environments, add that directory to PYTHONPATH to import them. NumPy/SciPy/SymPy/mpmath and compiler versions used by the internal attempts are listed in candidate/ENVIRONMENT.json. The archive is a public task and dependency distribution, not a complete historical model runner or a proof of customer acceptance. The full private review package separately retains the actual controller, frozen dispatch, model work and reviews.

The same frozen instance was supplied to three fresh internal solver contexts. Their outcome is reported separately after completion. The public data and rules do not change after observing attempts.
