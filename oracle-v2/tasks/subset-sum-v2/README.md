# Exact fixed-cardinality subset sum — v2

## Difficulty

The original v1 had 512 weights and required 256 selections. This separate v2 has 44 weights and requires 22 selections. All weights remain 512-bit positive integers. No original model result applies to v2. Difficulty against frontier models and suitability for the Brix scientific-workflow procurement are not yet established. This version has zero model trials.

## Reference solution

The solver enumerates all subsets of each 22-element half. It sorts the left subsets by 64-bit residue and cardinality, probes every matching residue for the right subsets, and verifies each candidate using full integer arithmetic. All modular collisions are retained, so filtering does not change correctness or completeness. The solver reads only public input and computes the answer. It does not read a saved witness, a construction seed, or authoring evidence. See `README_CN.md` for the proof and local reproduction commands.

## Verification

The verifier runs in a separate container with network access disabled. Only `/app/answer.json` is transferred from the agent. Its independent frozen data are checked against SHA-256 before exact outcome validation. Any mathematically valid output satisfying the documented schema is accepted; no fixed answer is compared. A missing or invalid output produces reward 0. Unexpected verifier-data corruption is an infrastructure error. Local checks and their limitations appear in `authoring/` or `evidence/`; repository-level validation records are under `../../validation/`.
