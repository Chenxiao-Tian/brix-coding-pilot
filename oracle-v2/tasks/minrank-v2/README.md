# Structured affine MinRank — v2

## Difficulty

The dimensions remain 128 by 128 with 512 binary coefficients and a rank bound of 64. The explicit new shared-image promise changes the problem substantially. The v1 random instance and its model results are separate. Difficulty against frontier models and suitability for the Brix scientific-workflow procurement are not yet established. This version has zero model trials.

## Reference solution

The solver recovers the common coefficient image W from the public matrices, constructs a quotient Q with kernel W, and computes K=ker(QM0). The public promise fixes rank(QM0)=64. The condition rank(A(x))<=64 is then equivalent to A(x)K=0, an exact linear system in the 512 unknown coefficients. The solver reads only public input and computes the answer. It does not read a saved witness, a construction seed, or authoring evidence. See `README_CN.md` for the proof and local reproduction commands.

## Verification

The verifier runs in a separate container with network access disabled. Only `/app/answer.json` is transferred from the agent. Its independent frozen data are checked against SHA-256 before exact outcome validation. Any mathematically valid output satisfying the documented schema is accepted; no fixed answer is compared. A missing or invalid output produces reward 0. Unexpected verifier-data corruption is an infrastructure error. Local checks and their limitations appear in `authoring/` or `evidence/`; repository-level validation records are under `../../validation/`.
