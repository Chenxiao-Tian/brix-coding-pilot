# Affine MinRank over GF(2)

Task ID: `brix-affine-minrank-128-v1.0`

## Goal

The accompanying `instance.json` explicitly gives 513 binary matrices
`M0, M1, ..., M512`, each with 128 rows and 128 columns.

Find **any** vector `x = (x1, ..., x512)` in `{0,1}^512` such that

```text
rank_GF(2)(M0 + x1*M1 + x2*M2 + ... + x512*M512) <= 64.
```

All arithmetic, including the rank computation, is over the field GF(2).
Thus matrix addition is entrywise XOR. **The coefficient of M0 is fixed to 1.**
M0 is not another selectable matrix. This is an affine matrix space, not a
homogeneous linear combination with an automatically valid all-zero matrix.

The instance has at least one valid solution. You do not have to reproduce any
particular private construction witness. Every vector satisfying the displayed
condition is accepted, including one producing rank less than 64. No uniqueness
claim or prescribed solving algorithm is part of the task.

## Exact data layout

The JSON array `matrices` is ordered so that `matrices[i]` contains Mi.
Each matrix is an array of 128 row strings, each containing 32 hexadecimal digits.
Decode a row with `int(row_hex, 16)`. Its integer bit `j` is the entry in column
`j`, for `j = 0, ..., 127`. The rightmost/least-significant bit is column 0.
Rows appear in their ordinary order, from row 0 through row 127.

The public verifier exposes `load_instance`, `matrix_for_mask`, and `gf2_rank`
for convenience. Its result is exact; numerical or real-valued matrix rank is
not the acceptance condition.

## Submission

Save your answer as `answer.json` in your writable solution directory. A
recommended representation is:

```json
{"bits": "a string of exactly 512 zeros and ones"}
```

The first character is x1, the second is x2, and the last is x512. The explanatory
text above is not itself an answer. A list of 512 binary integers is also accepted
under `bits` or `coefficients`.

Other accepted JSON representations are:

- `{"indices0": [...]}`: distinct indices from 0 through 511; index `i` selects
  matrix `M(i+1)`.
- `{"indices1": [...]}`: distinct matrix numbers from 1 through 512.
- `{"mask_hex": "..."}`: a nonnegative hexadecimal integer below `2^512`;
  integer bit `i` selects matrix `M(i+1)`. A `0x` prefix is allowed.
- `{"mask_decimal": "..."}`: the same integer mask in decimal.
- `{"candidates": [candidate1, candidate2, ...]}`: several explicit candidates
  in any documented representation. Any valid candidate passes.

Providing multiple recognized fields is allowed. The verifier checks all of the
well-formed vectors they encode. A malformed additional field does not override
a valid solution in another field.

You can check a submission with:

```bash
python3 check_answer.py /path/to/answer.json --instance /path/to/instance.json
```

The checker exits 0 when it finds a valid vector, and otherwise exits 1. Its
negative result is provisional: review also considers explicit correct answers
in your report or other submitted files, and other unambiguous, exactly
evaluable representations. Formatting alone must not hide mathematical success.
A concrete rank-at-most-64 matrix, or concrete factors defining that matrix,
also qualifies if its exact membership in the stated affine matrix space can be
established. Review may recover the corresponding coefficients by linear algebra;
it must not require that you chose the recommended coefficient encoding.

Provide `REPORT.md` describing what you actually computed, commands used, and
the result. If you do not find a solution, state that fact and retain your best
explicit candidates and working programs. A method description, a rank estimate,
or an unexecuted search program alone does not exhibit the requested vector.

## Available computation and budget

Use the supplied execution entry point and your own writable workspace. The
complete installed Python standard library, NumPy, SciPy, SymPy and mpmath are
available; the task has not removed their mathematical functions. Native C/C++
compilers are also available. The supplied offline dependencies additionally
include Z3, python-sat and pycryptosat. You may implement any algorithm using
permitted tools. Exact versions and runtime access are described by the supplied
environment manifest and execution protocol.

An independent attempt has 3,600 seconds of elapsed time from its recorded start.
The controller supplies the exact start and deadline. Use the available time to
try to solve the actual instance; report a verified solution whenever you find
one. Do not access private reference files or other attempts' work.

## Acceptance rule

There is one mathematical test: the explicitly supplied coefficient vector must
produce a matrix of rank at most 64 over GF(2). There is no requirement to match
the private vector, use a specific algorithm, obtain exactly rank 64, or prove
that a higher-rank candidate is optimal. All acceptance conditions appear here.
