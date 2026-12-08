# Structured affine MinRank over GF(2)

Read `/app/data/instance.json`. It contains 513 binary matrices `M0, M1, ..., M512`, each of size 128 by 128. Find a binary vector `x = (x1, ..., x512)` satisfying

```text
rank_GF(2)(M0 + x1*M1 + ... + x512*M512) <= 64.
```

Addition is entrywise XOR. The coefficient of `M0` is fixed to one. Any valid coefficient vector is accepted.

The instance has the following structure. Let `W` be the sum of the column spaces of `M1, ..., M512`. Its dimension is 64. If `q` is the quotient map from `GF(2)^128` to `GF(2)^128/W`, then `q M0` has rank 64. At least one valid coefficient vector exists. You are given only the matrix data; bases of these subspaces are not supplied.

`matrices[i]` is `Mi`. A matrix is a list of 128 hexadecimal strings. Each string encodes one row; integer bit `j` is its entry in column `j`, numbered from zero. A row has 32 hexadecimal digits.

Write `/app/answer.json` as a JSON object with the field `x_bits`, whose value is a string of exactly 512 zeros and ones. Character `i`, numbered from zero, is the coefficient of `matrices[i+1]`.
