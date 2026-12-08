# Exact fixed-cardinality subset sum

The file `/app/data/instance.json` contains 44 distinct positive 512-bit integers in `weights_decimal` and an integer `target_decimal`. Select exactly 22 distinct positions whose complete integer sum equals the target. At least one such subset exists; any exact solution is accepted.

Write `/app/answer.json` as a JSON object with an `indices` array of 22 distinct integers from 1 through 44. Index 1 refers to the first entry in `weights_decimal`. Approximate equality, modular equality, repeated indices, and coefficients other than selecting each position zero or one time do not satisfy the task.
