# Independent adjudication: screen02

## Verdict

**`completed_mathematical_failure`**. The attempt performed substantive computations and finalized a stable submission within its original clock. No accepted explicit coefficient vector, concrete matrix, or concrete factorization was found in the reviewed evidence.

| Finding | Result |
|---|---:|
| Final answer, independently recomputed exact GF(2) rank | **121** |
| Acceptance bound | **64** |
| Best full rank independently recomputed among the individually reviewed retained coefficient masks | **121** |
| Unique individually reviewed coefficient masks, excluding the seed pool | **145** |
| Materialized seed-pool records separately checked against the acceptance bound | **524,360** |
| Accepted witnesses | **0** |
| Closed command receipts | **25 of 25** |
| Controller timeouts or interruptions | **0** |
| Time remaining at voluntary seal | **189.222 seconds** |

The seed-pool verifier established that every retained record has rank at least 65. It did not calculate the full rank of every pool record. The solver's pool minimum of 124 is supported by the submitted source and log, and its saved best mask was independently verified at rank 124. Consequently, this review does **not** present 121 as an independently recomputed global minimum over every seed-pool record. This distinction does not affect the acceptance verdict.

## Contract and final answer

The governing contract is `candidate/TASK.md`, with lifecycle rules in `protocol/RUN_PROTOCOL.md`. It accepts any explicit vector of 512 binary coefficients satisfying

\[
\operatorname{rank}_{\mathbf F_2}\left(M_0+\sum_{i=1}^{512}x_iM_i\right)\le64.
\]

The coefficient of (M_0) remains one. A concrete matrix or concrete factors are also eligible if the resulting matrix has rank at most 64 and exact membership in the affine space. Agreement with a private construction witness, a particular algorithm, or the recommended JSON representation is unnecessary.

The sealed `answer.json`, the report, and the parent-captured final message supply the same mask:

```text
29d64ba8541a0258ac9e289bb363d5039b8f9b88047205205c1aace6b5ce229da56ac9cb2ef8e6083873f674eb925f28e0e873f52560cd80c9412148753383dc
```

The public checker was rerun on the sealed answer. It returned exit code 1, `passed: false`, exact rank 121, and no parsing warnings. A fresh implementation using column-ordered pivot elimination independently returned rank 121. Both methods include (M_0) before XORing the selected matrices.

Public instance SHA-256:

```text
f0f3467af8848df37cd5df53cafa70286ac47346cfe1aabba7a58814fbe9db55
```

Final answer file SHA-256:

```text
2b608b4f830452f7f608e9eca3329d6fe396b447bae8098c1188bafd52ce61eb
```

## Review scope and explicit candidates

The review covers this attempt's **58 sealed files**, **41 content-addressed source objects**, **25 command receipts**, their before/after manifests and stdout/stderr streams, registration, seal, submission manifest, and final message. The machine-readable companion lists the individual files, hashes, candidate encodings, matrix results, and receipt checks.

The supplied text inventory scanned 143 text files and streams. Its ten distinct recognized masks were independently reranked, and all ten ranks agreed. The scanner is useful for nested JSON and long literals, but does not establish completeness for short hexadecimal masks, complemented index lists, binary pools, or concrete matrices. Those cases received additional review.

### Named retained answers

| Retained answer | Exact rank |
|---|---:|
| `answer.json`; `kernel_best.json` | 121 |
| `kernel_base.json` | 125 |
| `pattern_best.json` | 125 |
| `sparse_best.json`; `sparse_first_best.json` | 123 |
| `sparse_remaining_best.json` | 124 |
| `pool_best.json` | 124 |
| Archived initial `answer.json` with mask `0x80000` | 126 |

The kernel log also preserves earlier best masks at ranks 124, 123, and 122. They were checked, rather than treating only the final file as the submission.

Manual interpretation of short hexadecimal output, sparse-search complement flags and one-based matrix indices, and the expressly stated zero/all-ones vectors yielded eleven distinct masks. Seven were absent from the automatic text inventory. Their ranks range from 123 through 128. These include the initial zero mask, a prefix mask, early sparse improvements, and two early continuation improvements. No interpretation rescued an accepted witness.

The archived source objects were mapped back to historical filenames. The versions absent from the sealed directory are the initial answer, an earlier report, an earlier summary, and an earlier report-writing script. Their differences contain no unreviewed matrix, factorization, or successful candidate.

### Binary files and concrete matrices

| File or group | Interpretation and exact review result |
|---|---|
| `seed_candidates.bin` | 33,559,040 bytes, comprising 524,360 little-endian 64-byte coefficient masks. Every record was checked against the rank bound; zero accepted records and zero trailing bytes. |
| `kernel_data.bin` coefficient section | 129 little-endian 64-byte masks: one affine base and 128 homogeneous direction masks. Each mask was also evaluated as a permissible standalone affine coefficient vector. Their minimum rank is 125. |
| `kernel_data.bin` matrix section | 129 matrices, each with 128 little-endian 16-byte row integers. The producer shifts rows right by three after ensuring the first three columns are zero. Both the literal stored matrices and the restored matrices were ranked and tested for affine membership. Their minimum rank is 123. Only restored record 0 is an affine member; it has rank 125. None of the literal stored matrices is an affine member. |
| `matrices.bin` | Its 513 matrices exactly match the public JSON, byte for byte, under the source-defined little-endian row encoding. Their minimum rank is 125. Only (M_0) itself is an affine member among these literal matrices, and it has rank 127. |
| Four native executables | `kernel_search`, `pool_search`, `sparse_search`, and `sparse_remaining` are ELF programs corresponding to retained C++ source and compilation commands. They are not additional data pools. No 128-digit hexadecimal or 512-digit binary answer literal was found in their retained bytes. |

Every binary exclusion from the supplied text inventory has therefore been interpreted. The kernel matrix bytes were checked against their producer's exact coefficient relation, not merely treated as arbitrary rank estimates.

Affine membership was checked by flattening each concrete matrix into 16,384 bits, constructing an exact XOR basis of the 512 selectable public matrices while retaining coefficient combinations, and reducing the target XOR (M_0). The selectable basis has dimension 512. The zero matrix fails this affine membership test.

The unrestricted factorization program would write `factor_uv_factors.json` only after a satisfying assignment. It returned unknown. No concrete factor output, factor answer file, or satisfying assignment appears in the sealed files, source archives, or command output. The source's description of (U) and (V) is an executed model formulation, not a materialized factorization witness.

### Assessment of the supplied verification helpers

The reviewed Python helper uses exact XOR and individual binary entries for rank computation. Its mask assembly fixes (M_0)'s coefficient to one, and its membership helper carries coefficient combinations correctly. All ten text-inventory results agreed with a separate fresh implementation.

The C++ seed-pool verifier forms each affine matrix from (M_0) and 64 lookup groups of eight coefficient bits. Its column-ordered binary elimination stops at 65 independent pivots for rejection. This is an exact lower-bound certificate sufficient to reject rank at most 64; it is not a full-rank calculation for rejected records. Candidates reaching rank at most 64 would be fully eliminated and written to the accepted-record output. The recorded run checked all 524,360 records, returned exit code 0, reported no trailing bytes, and produced an empty accepted-record file.

The pool producer and consumer establish the same little-endian encoding. The pool hash and byte size match the parent verification report. The verifier's public matrix binary was independently reconstructed from the public JSON and compared byte for byte. This review relies on that completed parent-captured pool verification after inspecting its logic, input identity, scope, and output; it did not repeat the entire pool computation.

## Actual recorded computations

The evidence supports a completed solve attempt rather than a missing answer caused by an unexecuted plan or broken environment.

| Computation | Recorded execution and result |
|---|---|
| Initial public-data checks | Loaded the public matrices and verifier, measured flattened dimension 513, and tested initial coefficient cases with best rank 126. |
| Pattern search | 9,338 prefix, suffix, periodic, and alternating-block masks; retained best rank 125. |
| Kernel-conditioned search | 384 fixed affine constraints, 128 free coefficient variables; 3,000,000 additional-kernel-vector guesses and 1,830,335 consistent systems. Logged completion after 124.623 seconds; best rank 121 first appeared at iteration 54,208. |
| Sparse masks and complements | First run completed 42,000,000 candidates. A continuation skipped that prefix and reached position 44,740,098, exactly the full family of coefficient weights 0–3 and their complements. Global retained best rank 123; continuation best rank 124. |
| Small-seed pool | Generated and evaluated 524,360 retained vectors from 65,545 seeds. Submitted best rank 124; all retained vectors independently rejected against the acceptance threshold. |
| First column-span Boolean chart | 537,088 variables; requested 900 solver seconds; returned unknown after approximately 931.611 wall seconds and 1,817,819 conflicts. Its 532,992-column XOR component exceeded the Gaussian limit, while Boolean search ran normally. |
| Second column-span Boolean chart | 1,053,184 variables; requested 900 solver seconds; returned unknown after approximately 960.182 wall seconds and 65,089 conflicts. The log confirms an active 16,384-by-16,896 Gaussian matrix. |
| Unrestricted (M=UV) model | 1,065,472 variables, 1,048,576 AND products, 16,384 XOR equations; requested 450 solver seconds. Returned unknown after approximately 503.635 wall seconds and 753,755 conflicts. No factors or model were produced. |
| Structural and generator probes | Matrix-power, centralizer, self-adjoint-form, and idealizer checks ran. MT and Berlekamp–Massey probes found no validated generator. Two 120-second Z3 PCG probes returned unknown. A 63,000-seed offset scan retained no hits. |

The first two Boolean formulations select column-span charts. The unrestricted (U), (V) formulation represents every matrix of rank at most 64. All three preserve the affine relation in their submitted encodings. Their unknown outcomes are **not UNSAT proofs**.

The sparse continuation's summary value 124 is the continuation's best rank, not the global rank of the combined sparse run. The report's global sparse rank 123 is consistent with the earlier log and its retained candidate.

No search program was rerun, no additional coefficient combinations were generated to improve the answer, and no submission was changed during adjudication. The mathematical work here consisted of evaluating already explicit masks and concrete matrices, including recovering coefficients only to test those concrete matrices' membership.

## Lifecycle, clock, and seal

Registration fixes the original start at **2026-12-07 15:28:49.216077 UTC** and deadline at **16:28:49.216077 UTC**, with a 3,600-second elapsed allowance.

The final recorded command ended at **16:25:35.896030 UTC**. The voluntary seal followed at **16:25:39.994217 UTC**: 3,410.778 seconds after registration and 189.222 seconds before the original deadline.

All 25 command directories have complete receipts, before/after manifests, and both output streams. Every command's start and end lie within the original clock. There is no controller timeout or interruption. The one command with exit code 1 completed its kernel search and then invoked the public checker, which correctly rejected rank 121. That exit status is a mathematical rejection, not an infrastructure failure.

The solver-internal time limits produced five unknown results: the three factorization runs and two PCG models. Their wrappers completed and closed normally. Longer observed wall times than the requested solver time limits remained within the controller timeouts and original deadline. This is consistent with recorded computation and scheduling, and does not establish a platform interruption.

Integrity checks found:

- All stdout/stderr sizes and hashes match their receipts.
- All before/after manifest hashes match their receipts, and consecutive command observations form an unbroken chain.
- Every historically referenced source object exists, and all 41 source objects match their content-addressed names.
- The sealed file set, byte sizes, and hashes match the submission manifest.
- The final command's before and after manifests equal the submission manifest.
- The submission manifest matches the seal's recorded hash, and the seal records a stable work observation.

Submission manifest SHA-256:

```text
8926736720300d34e64f93b184ddc54b469c45ecc3b5adb298f53c3b6110fcc0
```

The parent-captured final message agrees with the sealed answer, report, seal time, and receipt count. Its current hash is recorded in the JSON review. It was captured after sealing and is not part of the earlier sealed-work manifest.

## Limitations and follow-up

The verdict concerns this completed finite attempt and its explicit retained witnesses. It does not prove that the public instance lacks a solution, that rank 121 is globally optimal, or that all algorithms would fail.

The large non-retained kernel and sparse candidate sequences were not regenerated. Their source logic, completion logs, and retained improvements were inspected. All materialized binary pools were separately interpreted and checked. The seed-pool threshold/full-rank distinction is stated above.

The protocol's before/after manifests are observations, not an atomic trace of every byte read. The available evidence does not independently attest serving-model identity, token consumption, exclusive hardware allocation, or every possible model tool use. None of these limits exposes an unresolved defect in the recorded computation or retained submission.

An initial broad path listing exposed filenames outside this attempt. No other-attempt contents or private-reference contents were opened or used. No private witness was used for mathematical verification.

**No follow-up is required to classify this sealed attempt.** Its completed computations and exhaustive acceptance checks over the retained explicit data support `completed_mathematical_failure`.
