# Explicit graph Clique32 — v2

## Difficulty

The original v1 had 16,384 vertices. This separate v2 has 1,024 vertices and retains the requirement of at least 32 mutually adjacent vertices. The construction is synthetic, and no original model result applies to v2. Difficulty against frontier models and suitability for the Brix scientific-workflow procurement are not yet established. This version has zero model trials.

## Reference solution

The solver derives vertex ordering from public degrees, stores adjacency as integer bitsets, and performs branch-and-bound search. Greedy proper coloring provides a valid upper bound on clique extensions. Candidate sets always contain vertices adjacent to every selected vertex, so a returned set satisfies every pair constraint. The solver reads only public input and computes the answer. It does not read a saved witness, a construction seed, or authoring evidence. See `README_CN.md` for the proof and local reproduction commands.

## Verification

The verifier runs in a separate container with network access disabled. Only `/app/answer.json` is transferred from the agent. Its independent frozen data are checked against SHA-256 before exact outcome validation. Any mathematically valid output satisfying the documented schema is accepted; no fixed answer is compared. A missing or invalid output produces reward 0. Unexpected verifier-data corruption is an infrastructure error. Local checks and their limitations appear in `authoring/` or `evidence/`; repository-level validation records are under `../../validation/`.
