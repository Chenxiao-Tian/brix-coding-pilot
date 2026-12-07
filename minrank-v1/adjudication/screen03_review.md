# Independent adjudication — screen03

**Verdict: `completed_mathematical_failure`.** The final answer has exact GF(2) rank **121**. The best verified rank among the explicit retained coefficient candidates is also **121**, above the public bound of **64**. No accepted witness was found, and no unresolved infrastructure or evidence defect prevents classification of this completed attempt.

This review applies the frozen public contract in `candidate/TASK.md` and `protocol/RUN_PROTOCOL.md`: any valid coefficient vector, concrete matrix, or concrete factorization qualifies if its exact rank is at most 64 and its membership in the affine space with the coefficient of M0 fixed to one is established. Agreement with any private construction is unnecessary. Only screen03 was reviewed. No reference witness or other attempt was inspected, and no solving search was run or extended.

## Final answer and independent mathematics

The final coefficient mask, also printed in the final message, is:

```json
{"mask_hex":"0x69fadc6a10262a4337652f0cc8b8af94a1ef0b040141f4b09bcf7cca13cb493edf988268221ef671ace92905d0025e2c1ffdbe6"}
```

The public checker, an independently implemented forward-column elimination on packed binary rows, and the reviewed individual-bit Gauss–Jordan evaluator all return **121**. The public checker parses one candidate without warnings and returns `passed: false`.

`candidate_certificate.json` contains exactly 128 binary matrix rows. They equal the matrix obtained from the final coefficient mask. Exact elimination in the 16,384-dimensional flattened matrix space recovers that same mask, so affine membership is established independently of the submitted coefficient label. The seven supplied right-kernel vectors all annihilate the matrix and have exact GF(2) rank seven. Together with matrix rank 121, they certify nullity seven. This is a valid certificate for the submitted higher-rank matrix, with no hidden rank-at-most-64 witness.

## Explicit candidates and alternative representations

| Evidence | Review scope | Exact result |
|---|---|---|
| Mechanical text inventory | 104 text files, 11 distinct recognized coefficient masks | Minimum rank 121; none passes |
| `kernel_coeffs.bin` | All 129 records, 64-byte little-endian masks | Rank 125: 3; rank 126: 10; rank 127: 79; rank 128: 37 |
| Explicit best points in logs | Ten distinct candidates decoded from low-weight indices/complement flags or specified Gray-code positions | Ranks 121–127; all recorded ranks agree |
| Union of coefficient candidates above | **141 distinct masks**, after deduplication | Minimum rank **121**; zero accepted |
| `candidate_certificate.json` | Concrete 128 by 128 matrix and seven kernel vectors | Matrix is an affine member of rank 121 |
| `kernel3.bin` | All 129 concrete matrix records | Rank 124: 19; rank 125: 110; only record 0 is an affine member |
| `matrices.bin` | All 513 matrices, byte-compared to the public instance | Rank 125: 2; rank 126: 49; rank 127: 293; rank 128: 169; only M0 belongs to the affine space |

These rows overlap where the same candidate occurs in several forms. The 141 count is the deduplicated coefficient total; public-input and homogeneous-direction matrices are separately reviewed concrete records.

The text inventory is useful but incomplete by itself: its recognized keys do not capture most short hexadecimal strings under `particular_mask_hex` and `basis_masks_hex`. Every one of those 129 values matches its little-endian record in `kernel_coeffs.bin`, and all were independently checked as literal coefficient vectors. This closes that inventory gap.

The submitted setup source establishes the meaning of `kernel3.bin`: record 0 is the affine base M0 plus the particular coefficient combination; the other 128 records are **homogeneous directions**, with no M0 contribution. Each stored matrix exactly matches this meaning. All have columns 0, 1, and 2 zero. The relevant 384 constraints have rank 384, and the retained coefficient directions have rank 128. The coefficient matrices have flattened dimension 512, while all 513 public matrices have dimension 513. Affine membership checks reject all homogeneous directions as standalone matrices.

The parent's native pool verifier was inspected. It includes M0, correctly decodes 64-byte little-endian masks, and rejects by stopping exact elimination once rank reaches 65. Its result is a lower-bound rejection for all 129 records, not a full-rank inventory. This adjudication independently obtains their complete ranks, and verifies that its trusted public-matrix binary matches the public JSON bytes after the documented decoding.

The logs identify five low-weight best points and five kernel-search best points. For the kernel points, the source defines coefficient mask `base XOR directions_selected_by_Gray(step)`, where `step = tested - 1`. Decoding only those recorded positions yields the stated exact ranks, including the final rank-121 point at `tested = 82,495,868`. This is verification of recorded points; no additional trial points were searched.

No concrete SAT factor values, satisfying assignment, `sat_candidate` file, or other unambiguous low-rank matrix/factorization is present in the sealed work, archives, reports, final message, or captured output. The right-kernel vectors certify the submitted matrix; they are not a factorization of a different candidate. The native executable files are retained programs associated with the inspected sources and compile receipts, not standalone solution witnesses.

## Computation actually performed

The receipts, source, and logs support substantive execution:

- The solver computed all public-matrix ranks and flattened dimension, and performed MT19937 recurrence and Berlekamp–Massey structure screens. Those screens produced no usable recurrence or answer.
- The native low-weight search evaluated all weights zero through three and their complements: `2 × sum(C(512,j), j=0..3) = 44,740,098` candidates. The log ends normally after **405.06 seconds**, with best rank **123**. The earlier 262,658-point weight-zero-through-two run is included in that count.
- The native kernel search evaluated **170,786,816** points in the specified Gray-code prefix of the 128-dimensional affine coefficient subspace. It finishes normally after **1,800.28 seconds**, with best rank **121**. The preliminary one-million-point benchmark is the same initial prefix and is not added to the long-run total. The executed prefix varies at most the first 28 recorded directions; the entire 128-dimensional space was not exhausted.
- The rank engine's recorded validation compared 742 matrices against the public Python routine: 513 public matrices, 129 constructed exact-rank controls, and 100 random affine test matrices, with no recorded mismatch. Its source and output were reviewed; the random controls were not regenerated during adjudication.

| SAT execution | Variables | Requested solve limit | Observed outcome |
|---|---:|---:|---|
| Rank 124, fixed 124 rows, native factor parity | 80,880 | 30 seconds | Unknown; measured solve 64.583 seconds |
| Rank 124, fixed 124 rows, CNF factor parity | 143,856 | 20 seconds | Unknown; measured solve 23.706 seconds |
| Rank 120, fixed 120 rows, CNF factor parity | 262,592 | 60 seconds | Unknown; measured solve 62.182 seconds |
| Rank 64, fixed 56 rows, canonical pivots | 1,186,284 | 1,700 seconds | Supervisor terminated and waited at the 1,730-second wall limit; exit −15; no model |
| Rank 64, no fixed rows, canonical pivots | 1,600,096 | 240 seconds | Handled 270-second subprocess wall timeout; measured 270.080 seconds; no model |

The rank-64 model with 56 fixed rows restricts the search. The later model fixes no initial rows and encodes A = UV for U of size 128 by 64 and V of size 64 by 128, with canonical ordered pivots. Its source can express any matrix of rank at most 64, including lower ranks after extending a column-space basis. Both executions reached active SAT solving but returned no model. No timeout or unknown result is interpreted as an unsatisfiability proof.

The canonical SAT source shadows its timer variable with a loop index, so raw `build_seconds` fields are invalid. The final report corrects this before sealing. Controller and supervisor elapsed times remain usable; this instrumentation defect does not change any matrix, factor constraint, or rank computation.

## Lifecycle, deadline, and evidence integrity

| Event | UTC |
|---|---|
| Original start | 2026-12-07 15:28:59.874550 |
| Original deadline | 2026-12-07 16:28:59.874550 |
| Last controlled command end | 2026-12-07 16:26:50.610906 |
| Seal | 2026-12-07 16:26:50.831723 |

The attempt voluntarily finalized after **3,470.957 seconds**, leaving **129.043 seconds** of its original 3,600-second allowance. All commands finish before the original deadline, and every effective controller timeout is within the remaining allowance. The protocol permits voluntary early finalization.

All **23 command receipts** are complete: 21 exit zero; two exit one because the public checker rejected rank-124 and rank-123 candidates. There are no recorded controller timeouts or interruption signals. The internal SAT timeouts were handled by the supervisor/subprocess code, with closed controller receipts. Native compilation and execution, the solver library, and the public checker all functioned. Exploratory rejected solver option names were caught and followed by supported configurations; they do not leave an unresolved environment defect.

Integrity verification found **no mismatch**. All 34 sealed files match the submission manifest. The manifest digest matches both the seal and the last command's after-manifest. All 29 source objects match their content-addressed names and referenced digests. The 46 captured streams and 46 before/after manifest files match their receipt hashes, and the sequential manifest chain has no discontinuity. A second observation of every sealed-file hash also matches. The seal reports a stable work observation and no receipt issues.

The parent-captured final message is present and echoes the same mask and seal. It is outside the work manifest; its own hash is recorded in the attached evidence inventory. No success is suppressed because of formatting, because of a higher-rank final answer, or because an answer differs from a private reference.

## Scope and limitations

This verdict concerns the completed attempt and its explicit retained evidence. It neither proves that the instance lacks a solution nor establishes optimality of rank 121. Search counts and trajectories are supported by reviewed source, logs, and closed receipts; the two large searches were not replayed during evaluation and are not claimed to contain mutually disjoint points. Their full trial histories were not materialized as candidate pools. Every actually retained coefficient pool, concrete matrix record, and identified alternate answer form was checked.

The protocol's stated limits remain: manifests are observations, not atomic attestations of every byte read; serving-model identity, token use, exclusive resources, and isolation of all possible model tools are not independently attested. General algorithm research claimed by the solver was not reconstructed from local command receipts. None of those limits supplies an unresolved defect in the recorded mathematical attempt.

**Required follow-up for this verdict: none.** No new solving attempt, clock reset, candidate improvement, submission modification, reference access, or review of another attempt occurred.

## Retained sealed-file inventory

All files below are included in the hash-checked inventory. Source archives, command streams, receipts, and per-record results are enumerated in `screen03_review.json`; the independently computed details are also retained in `screen03_verification_details.json`.

| Sealed file | Bytes |
|---|---:|
| `REPORT.md` | 7,157 |
| `answer.json` | 126 |
| `best_kernel.json` | 144 |
| `best_lowweight.json` | 524 |
| `candidate_certificate.json` | 5,599 |
| `check_result.json` | 338 |
| `checker_cli.log` | 338 |
| `complete_run_status.json` | 222 |
| `engine_validation.json` | 201 |
| `final_summary.json` | 1,022 |
| `kernel3.bin` | 264,192 |
| `kernel_benchmark.log` | 209 |
| `kernel_coeffs.bin` | 8,256 |
| `kernel_long.log` | 1,989 |
| `kernel_result.json` | 54 |
| `kernel_setup.json` | 15,385 |
| `long_run_events.json` | 498 |
| `lowweight.log` | 329 |
| `lowweight3.log` | 4,710 |
| `matrices.bin` | 1,050,624 |
| `rank_batch` | 16,392 |
| `rank_batch.cpp` | 826 |
| `run_long.py` | 2,280 |
| `sat120cnf.log` | 5,435 |
| `sat124.log` | 1,267 |
| `sat124cnf.log` | 1,439 |
| `sat64canonical.log` | 49,935 |
| `sat64complete.log` | 5,866 |
| `sat_results.jsonl` | 585 |
| `search_kernel` | 27,408 |
| `search_kernel.cpp` | 2,375 |
| `search_lowweight` | 27,624 |
| `search_lowweight.cpp` | 2,666 |
| `search_sat.py` | 3,366 |
