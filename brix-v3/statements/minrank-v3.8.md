# Affine rank minimization over the binary field

Given a structured synthetic matrix family over GF(2), find any assignment of binary coefficients such that

    rank_GF(2)(M0 + x1 M1 + ... + x121 M121) <= 87.

All arithmetic is over GF(2). Addition is entrywise XOR. The coefficient of M0 is fixed to 1. At least one qualifying assignment exists. The assignment need not minimize rank any further.

## Input

Read the fixed file `/app/data/instance.json`. The list `matrices` contains M0 through M121 in that order. Each matrix has 256 rows and 256 columns. A row is a 64-digit hexadecimal string interpreted as an unsigned integer. Its bit j, counting from zero at the least significant bit, is the entry in column j. Row indices start at zero.

## Output

Write `/app/answer.json` as one JSON object with an `x_bits` field. Its value must be a string of exactly 121 characters, each either `0` or `1`. Character i, indexed from zero, specifies the coefficient of `matrices[i+1]`. The verifier recomputes the matrix and its exact binary rank. Any qualifying vector is accepted.
