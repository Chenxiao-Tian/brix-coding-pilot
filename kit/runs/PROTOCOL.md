# Pilot run record, November 25, 2026 (New York date)

Two fresh coding-assistant contexts (A and B) each received an independent copy of the same candidate directory and the same instructions. The instructions restricted work to that copy and prohibited web access, additional agents and grader feedback. Candidates could read the task, sources and public tests, run local commands and edit files. Each submitted once; no retry after grading. These were working-directory and instruction boundaries, not an enforced air gap.

Public TASK.md SHA-256: 6138144f997f9507633acaf4f4f09f930bd54f70cecc182d5c655739a8f807a5. Frozen rubric SHA-256: 4adb64f4dc8cd4ec9a436c9d23037273de8405fde5cf3a3239f9ad49c9e9b424. The named requirements and weights were frozen before receiving the blind submissions. Uncommitted source changes and new tests were captured as git-style patches. Each regrade starts with original source. JSON receipts identify patch SHA-256.

A reported 8 public-plus-added tests passing, B reported 10. Both were reproduced independently. After locking submissions, reviewers discovered inadequacies in both the grader and the initial reference patch. Two follow-up probes and a corrected reference were added, retaining the first grader outputs. Supplementary scores are retrospective. See reviewer/evidence/independent_review.md and runs/A/editorial.md and runs/B/editorial.md for the scope disagreement.

Both contexts used the same available coding-assistant system. Exact deployment identity, token budgets, metered costs, professional human labor, and complete command-by-command trajectories were not captured. We provide submitted patches and reproducible evidence, not certified training trajectories or customer-model rankings.
