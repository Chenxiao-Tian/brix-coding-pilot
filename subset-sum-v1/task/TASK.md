# Compute an exact fixed-cardinality subset sum

Task ID: **brix-fixed-cardinality-subset-sum-v1.0**.

The ordered list in `instance.json` contains 512 distinct positive integers,
each with exactly 512 bits. The same file gives a target integer T in full
decimal form. The instance file SHA-256 is
`b9d5706fabdaade97fe389f8c15e81c796803c44ad60367022856584f35c3d08`.

## Required result

Find and explicitly identify **exactly 256 distinct indices from 1 through
512**, inclusive, for which the sum of the corresponding weights is exactly T.
Index 1 means the first entry of `weights_decimal`. Order does not matter.

At least one correct subset exists. Any subset satisfying the public conditions
is a complete answer; it need not equal the retained reference. No uniqueness
claim or prescribed solution method is part of this task. Use exact integer
arithmetic: a close sum, an approximate solution, or a subset of a different
size does not satisfy the question.

Write the result preferably as `{"indices": [ ... ]}` in `answer.json`, with
all 256 indices explicitly included. The public checker also accepts decimal
integer strings; `selected_indices`, `subset`, or `indices_one_based` lists;
an explicitly named `indices_zero_based` list; a 512-entry `bits` or `bitstring`
whose first entry selects index 1; an integer `mask` or hexadecimal `mask_hex`
whose least significant bit selects index 1; or a `weights` list containing
exactly the selected public weights. A bare index list is accepted too.
If several representations are present, any valid one receives credit.

An otherwise valid explicitly identified subset in your report or artifacts
will receive mathematical review rather than being rejected solely for
formatting. A fully specified exact representation with cheaply evaluable
arithmetic is also reviewable. Describing a general search algorithm, leaving
an unexecuted search to the evaluator, estimating difficulty, or referring to
“a subset that sums to T” does not by itself compute the requested subset.

The checker is public and may be run as often as useful. Its mathematical
conditions are exactly the stated count, distinctness, index bounds, and sum.
There are no hidden additional mathematical inputs. The reference was retained
during construction and is outside the solver environment; this does not give
an algorithm for recovering it from the public input. This is a newly generated
combinatorial exercise, not data extracted from an external system.

## Available computation and tools

You have Python 3.12 with arbitrary-precision integers, the standard library,
full unmodified SymPy 1.14.0, and vendored mpmath 1.3.0. No mathematical library
function body has been removed. The supplied SymPy source is the authenticated
commit `16fa855354eb7bcabd3fe10993841e03b1382692`. You may read it, use it,
and develop any additional mathematical code under `solution/`. The supplied
environment requires no package installation.

All shell commands must use your assigned fixed capsule entry. Inside, the
workspace is `/work`. Run Python through `python3 -I -S runtime/python.py`.
For example:

```sh
python3 -I -S runtime/python.py -c 'from sympy import Matrix; print(Matrix([[2,1],[1,3]]).det())'
python3 -I -S runtime/python.py check_answer.py answer.json
python3 -I -S runtime/python.py solution/your_program.py
```

You may write `answer.json`, `SUBMISSION.md`, and files under `solution/`.
The supplied library, runtime, task, instance and checker remain read-only.
Do not retrieve private reference files, inspect sibling attempts or grading
paths, use another model, access apps or prior conversations, or access the
internet. Any mathematical method operating on the public input is allowed.

Command processes have isolated mounts and a filter blocking non-UNIX network
sockets. This describes those processes, not every possible model API. Other
attempts and private reference files are absent from the command-process
mounts; respect the additional tool rules. Actual command stdout/stderr and
before/after file manifests are recorded for review. These manifests are
observations, not a guarantee of an atomic snapshot during concurrent writes.

## Time and submission

The requested configuration is `gpt-6.2-astra / max` with a fresh context and
3,600 elapsed seconds after the environment preflight. There is no specified
numerical token cap. Work toward solving the instance until solved or the
recorded deadline. The launcher bounds commands by that original deadline.
The per-command timeout defaults to 300 seconds and may be set up to 900
seconds; a shorter remaining original budget always takes precedence. Repeated
commands and checkpoints are allowed within the same 3,600-second attempt.

At submission, record actual algorithms, commands, results, remaining
uncertainty and UTC completion time in `SUBMISSION.md`, stop writes, and return
your result. A correct answer receives credit regardless of method. Any issue
with formatting, runtime or interrupted execution requires review before an
outcome is assigned. Failure under this budget is an observed result, not a
proof of impossibility or a general computational lower bound.
