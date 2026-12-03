# DeltaLedger v6 — candidate distribution

One original synthetic engineering task: incremental relational views and recursive directed-graph reachability, with atomic multi-source commits, exact transaction retries and durable recovery. Python standard library only.

## Download the solver input

- [Candidate ZIP](downloads/Brix_Candidate_v6.zip)
- [Candidate tar.gz](downloads/Brix_Candidate_v6.tar.gz)
- [Archive SHA-256 values](downloads/SHA256SUMS.txt)
- [Task contract](candidate/TASK.md), [source manifest](candidate/MANIFEST.sha256), [English sample card](SAMPLE_CARD_EN.md)

The ZIP and tar.gz contain the same 19 files. They use standard compression and have been extracted and compared byte for byte. The candidate has legacy source, the full behavior contract, public examples and reproducible resource workloads. It contains no reference solution, private grader or previous model submission.

For independent evaluation, provide only this exported candidate to a fresh, access-controlled solver environment. The repository's older `kit/` and `deliverables/` directories contain v4 answers and review evidence; a whole-repository clone is not a clean solver input. The complete v6 review package is distributed privately to the reviewer.

## Local use

Extract the Candidate archive and enter its top-level directory:

```bash
python -m unittest discover -s tests -v
```

The legacy smoke and reach examples already pass. The retry target test intentionally fails on the starter. Implement the task in `ivm/`, add focused tests under `submission_tests/`, and retain the supplied task/tests/workloads unchanged. The full resource envelope and storage compatibility requirements are in the task contract.

Evaluation is calibrated on Linux x86-64 / CPython 3.12. No network service or third-party dependency is required. Any implementation satisfying the published contract and resources is acceptable; no particular algorithm or sequence of mistakes is required.

## Status

The reference passed 45 automatic test methods and seven resource workloads. Fourteen intentionally incorrect implementations were rejected by designated semantic checks. These are engineering results, not model-difficulty certification. The clean extracted review package also reproduced its engineering checks and file-integrity checks.

The intermediate v5 version had three automatic exploratory successes and was superseded. v6 is a separate frozen version and three-attempt batch. **All three v6 exploratory submissions also automatically passed all 45 tests and seven workloads. The current version is not presented as meeting the difficulty target.** The aggregate is in [STATUS.json](STATUS.json). Formal target-model calibration and client manual acceptance remain pending. Local exploratory model settings and budgets cannot be silently substituted for the client's actual deployment.

This project is original, synthetic and AI-assisted. It is not an official FrontierCode release, a real upstream issue or an assertion of customer acceptance. Newly authored v6 code is provided under [MIT](LICENSE); legacy v4 material keeps its existing license and provenance.
