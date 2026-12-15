"""Independent verifier. Uses only the two observed archives and submitted codes.

Invalid submissions raise ValueError. No generator or reference solver is imported.
"""
from decimal import Decimal, localcontext
from pathlib import Path

import numpy as np


def _codes(value):
    if type(value) is not list or len(value) != 96:
        raise ValueError("electronics must have 96 rows")
    for i, row in enumerate(value):
        if type(row) is not list or len(row) != 96:
            raise ValueError("electronics must have 96 columns")
        for j, x in enumerate(row):
            if type(x) is not int or not (x == 10001 if i == j else -96 <= x <= 96):
                raise ValueError(f"electronics code at [{i}][{j}]")
    return np.asarray(value, dtype=np.int64)


def _validate_dither(path, e):
    # Check the six upper triangles directly, without inferring missing diagonals.
    raw = path.read_text(encoding="ascii").splitlines()
    i, j = np.triu_indices(96, k=1)
    if len(raw) != i.size or any(len(line.split()) != 8 for line in raw):
        raise ValueError("invalid dither measurement dimensions")
    rows = np.asarray([[int(s) for s in line.split()] for line in raw], dtype=np.int64)
    if not np.array_equal(rows[:, 0], i) or not np.array_equal(rows[:, 1], j):
        raise ValueError("invalid dither pair indices")
    if np.any(rows[:, 2:] < 0) or np.any(rows[:, 2:] >= 4096):
        raise ValueError("invalid 12-bit counter word")
    for b in range(3):
        sl = slice(32*b, 32*b+32)
        products = e[i, sl] * e[j, sl]
        if not np.array_equal(products.sum(axis=1) % 4096, rows[:, 2+2*b]):
            raise ValueError(f"electronics dither mismatch in bank {b}, setting 0")
        if not np.array_equal((products @ (33 + np.arange(32)//4)) % 4096, rows[:, 3+2*b]):
            raise ValueError(f"electronics dither mismatch in bank {b}, setting 1")


def _archive(path):
    rows = path.read_text(encoding="ascii").splitlines()
    if len(rows) != 96:
        raise ValueError("invalid mixed archive dimensions")
    y = np.empty((96, 96), dtype=object)
    for i, line in enumerate(rows):
        row = line.split()
        if len(row) != 96-i:
            raise ValueError("invalid mixed archive dimensions")
        for j, s in enumerate(row, i):
            v = Decimal(s)
            if not v.is_finite() or v.as_tuple().exponent != -94:
                raise ValueError("invalid mixed archive format")
            n = v.scaleb(92)
            if n != int(n):
                raise ValueError("mixed archive off its exact decimal grid")
            y[i, j] = y[j, i] = int(n)
    return y


def check(data_path, submitted_electronics):
    """Validate codes and all observations, returning C for the existing physics check.

    The caller must still compare the returned entries with the proposed network's
    independently synthesized covariance under the original absolute tolerance.
    """
    data = Path(data_path)
    e = _codes(submitted_electronics)
    _validate_dither(data / "dither.txt", e)
    with localcontext() as ctx:
        ctx.prec = 128
        y = _archive(data / "covariance.txt")
        # Solve E P E^T = Y over integers, P = 10^84 C. Floating point merely
        # proposes corrections. Only an exact integer residual of zero can pass.
        # Every legal E satisfies ||E/10000 - I||_2 <= (1+95*96)/10000 < 1.
        inv = np.linalg.inv(e.astype(float))
        z = e.astype(object)
        asint = np.frompyfunc(int, 1, 1)
        p = np.zeros_like(y)
        error = y
        for _ in range(15):
            correction = inv @ error.astype(float) @ inv.T
            p += asint(np.rint(correction))
            error = y - (z @ p @ z.T)
            if (error == 0).all():
                if not np.array_equal(p, p.T):
                    raise ValueError("latent covariance is not symmetric")
                return [[Decimal(x).scaleb(-84) for x in row] for row in p]
        raise ValueError("mixed archive is inconsistent with an 84-place latent covariance")
