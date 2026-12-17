"""EA-509 Stage I-B. Exact paired power differences from a balanced phase plate."""
import json
from pathlib import Path

import numpy as np

Q = 61
FRAMES = 18000
LAGS = np.arange(31, dtype=np.int64)


def _integers(values, length, lower, upper, name):
    if (type(values) is not list or len(values) != length or
            any(type(z) is not int or not lower <= z <= upper for z in values)):
        raise ValueError(f"{name} must contain {length} integers in [{lower},{upper}]")


def _responses(plate, count):
    if type(plate) is not list or len(plate) != count:
        raise ValueError(f"plate must contain {count} rows")
    seen = set()
    for row in plate:
        _integers(row, 24, 0, Q-1, "row of plate")
        if not any(row):
            raise ValueError("plate row cannot be zero")
        key = min(tuple(row), tuple((-x) % Q for x in row))
        if key in seen:
            raise ValueError("plate repeats a row up to sign")
        seen.add(key)
    return np.ascontiguousarray(np.asarray(plate, dtype=np.float32).T)


def _lags(commands, bt):
    # Compute the unstepped phase histogram for one representative per pair.
    # Dot products consist of nonnegative integers, including all partial
    # sums, at most 24*60**2 = 86400. They are exact in binary32 and int32.
    z = (commands % Q).astype(np.float32)
    hist = np.empty((len(z), Q), dtype=np.int64)
    for start in range(0, len(z), 64):
        bins = (z[start:start+64] @ bt).astype(np.int32)
        bins %= Q
        for i, row in enumerate(bins):
            hist[start+i] = np.bincount(row, minlength=Q)
    # Add the opposite responses, including a second count at phase zero.
    hist += hist[:, (-np.arange(Q)) % Q]
    # Every ordered pair of paths contributes once at its own lag. At lag
    # zero all diagonal terms and every ordered collision are included.
    out = np.empty((len(z), len(LAGS)), dtype=np.int64)
    for lag in LAGS:
        out[:, lag] = np.einsum("ij,ij->i", hist, np.roll(hist, lag, axis=1))
    return out


def check(root, plate, steps):
    """Return exact match counts. Malformed answer fields raise ValueError."""
    root = Path(root)
    paths = json.loads((root / "plate.json").read_text(encoding="utf-8"))["paths"]
    _integers(steps, FRAMES, 1, 30, "steps")
    bt = _responses(plate, paths // 2)
    # Applying step h to each phase relabels the lags by multiplication by h.
    # Pull back measured lags by h^{-1}, then fold via C(-r) = C(r).
    inverse = np.array([pow(h, -1, Q) for h in steps], dtype=np.int64)
    idx = (inverse[:, None] * LAGS) % Q
    idx = np.minimum(idx, Q-idx)
    with np.load(root / "plate.npz", allow_pickle=False) as data:
        values = _lags(data["u"], bt) - _lags(data["v"], bt)
        err = np.take_along_axis(values, idx, axis=1) - data["D"]
    return {
        "plate_frames_matched": int(np.count_nonzero(~err.any(axis=1))),
        "plate_frames": FRAMES,
        "plate_different_bins": int(np.count_nonzero(err)),
        "plate_max_error": int(np.abs(err).max()),
    }
