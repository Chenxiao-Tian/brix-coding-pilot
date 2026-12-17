#!/usr/bin/env python3
"""Independent EA-509 v3 replay. Use --compare for the gate-ablation analysis.
Requires Python 3.10+, NumPy and SciPy. Reads only the public data and submission.
"""
import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import fft
from scipy.optimize import linprog, minimize_scalar

PUBLIC = Path(__file__).resolve().parents[1] / "public"
CONFIG = json.loads((PUBLIC / "input.json").read_text("utf-8"))
PLATE = json.loads((PUBLIC / "plate.json").read_text("utf-8"))
GAINS = np.arange(1, 27, dtype=np.int64)
Q = 509


def require(ok, message):
    if not ok:
        raise ValueError(message)


def object_from_pairs(items):
    out = {}
    for key, value in items:
        require(key not in out, "repeated object key")
        out[key] = value
    return out


def reject_number(_):
    raise ValueError("nonfinite literal")


def read_candidate(file):
    with Path(file).open("rb") as stream:
        blob = stream.read(8388609)
    require(len(blob) <= 8388608, "file too long")
    doc = json.loads(blob.decode("utf-8"), object_pairs_hook=object_from_pairs,
                     parse_constant=reject_number)
    require(isinstance(doc, dict) and doc.keys() == {"X", "strides", "design", "plate", "steps"},
            "incorrect envelope")
    return doc


def int_vector(a, length, lo, hi):
    require(isinstance(a, list) and len(a) == length, "wrong integer vector length")
    require(all(type(t) is int and lo <= t <= hi for t in a), "invalid integer code")
    return tuple(a)


def scalar(x, lo, hi):
    require(type(x) in {int, float} and lo <= x <= hi, "real field outside bounds")
    return float(x)


def power_coeff(first, second):
    # Coherent deposits add before power detection. ifft(..., norm='forward')
    # uses sign + and unit scaling, directly implementing each forward sweep.
    def power(y):
        return np.abs(fft.ifft(y, axis=1, norm="forward", workers=1))**2
    diff = power(first) - power(second)
    coeff = fft.fft(diff, axis=1, norm="forward", workers=1)
    rounded = np.rint(coeff.real)
    noise = float(np.max(np.abs(coeff-rounded)))
    half = rounded.shape[1] // 2
    if noise > 1e-3 or not np.array_equal(rounded[:, 1:half+1], rounded[:, :half:-1]):
        raise RuntimeError("FFT precision or symmetry check failed")
    predicted = rounded[:, :half+1].astype(np.int64)
    # Guard against an entire integer of Fourier-rounding error. Compute
    # a second time by exact linear convolution and fold at the period.
    def circular(hist):
        period = hist.shape[1]
        taps = hist.astype(np.int64, copy=False)
        linear = np.stack([np.convolve(row, np.roll(row[::-1], 1)) for row in taps])
        linear[:, :period-1] += linear[:, period:]
        return linear[:, :half+1]
    if not np.array_equal(circular(first)-circular(second), predicted):
        raise RuntimeError("FFT disagrees with exact linear convolution")
    return predicted, noise


@lru_cache(maxsize=8)
def replay(matrix_tuples, stride_tuple):
    # Caches only avoid re-evaluating identical inputs within mutations.py.
    matrix = np.array(matrix_tuples, dtype=np.int64)
    h = np.array(stride_tuple, dtype=np.int64)
    with np.load(PUBLIC / "traces.npz", allow_pickle=False) as f:
        a, b, observed = f["u"], f["v"], f["D"].astype(np.int64)
    matched = mismatches = worst = 0
    noise = 0.0
    for begin in range(0, len(h), 200):
        idx = slice(begin, begin+200)
        def taps(z):
            positions = ((z.astype(np.int64) @ matrix.T) * h[idx, None]) % Q
            hist = np.zeros((len(z), Q))
            for i, amp in enumerate(GAINS):
                hist[np.arange(len(z)), positions[:, i]] += amp
            return hist
        model, eps = power_coeff(taps(a[idx]), taps(b[idx]))
        noise = max(noise, eps)
        delta = np.abs(model - observed[idx])
        matched += int((delta.max(axis=1) == 0).sum())
        mismatches += int(np.count_nonzero(delta))
        worst = max(worst, int(delta.max()))
    return dict(frames_matched=matched, frames=len(h), different_bins=mismatches,
                max_error=worst, fft_roundoff=noise)


def serialize_plate(plate):
    require(type(plate) is list and len(plate)*2 == PLATE["paths"], "plate size")
    for row in plate:
        int_vector(row, 24, 0, 60)
    return np.asarray(plate, dtype=np.uint8).tobytes()


@lru_cache(maxsize=3)
def expanded(plate_bytes):
    # Explicitly expand BOTH paths and check for any duplicate among all N
    # paths. A 24-byte record is injective over all 24 phase codes.
    reps = np.frombuffer(plate_bytes, dtype=np.uint8).astype(np.int32).reshape(-1, 24)
    paths = np.concatenate([reps, -reps % 61], axis=0)
    ids = np.ascontiguousarray(paths, dtype=np.uint8).view("V24").ravel()
    require(np.unique(ids).size == PLATE["paths"], "zero path or repeated path up to sign")
    return paths


@lru_cache(maxsize=16)
def plate_replay(plate_bytes, step_bytes):
    # Move the step into each command before evaluating all 95,416 paths.
    # Binary64 matrix multiplication is exact here. All partial sums are
    # nonnegative integers up to 24*60*60 = 86400, below 2**53. Also check
    # an integer projection in each block. Sign pairs are handled by direct
    # expansion, without reflecting a half histogram.
    commands = np.frombuffer(step_bytes, dtype=np.uint8).astype(np.int32)
    paths = expanded(plate_bytes)
    paths_t = np.ascontiguousarray(paths.T, dtype=np.float64)
    with np.load(PUBLIC / "plate.npz", allow_pickle=False) as f:
        first, second, observed = f["u"], f["v"], f["D"]
    def taps(z):
        scaled = (z.astype(np.int32) * commands[:, None]) % 61
        tables = np.empty((len(z), 61), dtype=np.int64)
        for start in range(0, len(z), 64):
            slot = (scaled[start:start+64].astype(np.float64) @ paths_t).astype(np.int32)
            if not np.array_equal(slot[0], paths @ scaled[start]):
                raise RuntimeError("plate integer projection check failed")
            slot %= 61
            for i, row in enumerate(slot):
                tables[start+i] = np.bincount(row, minlength=61)
        return tables
    a, b = taps(first), taps(second)
    prediction, noise = power_coeff(a, b)
    delta = np.abs(prediction-observed)
    return dict(plate_frames_matched=int((delta.max(axis=1) == 0).sum()),
                plate_frames=len(observed), plate_different_bins=int(np.count_nonzero(delta)),
                plate_max_error=int(delta.max()), plate_fft_roundoff=noise)


@lru_cache(maxsize=3)
def gate_factors(plate_bytes):
    y = expanded(plate_bytes)
    gates = np.array(PLATE["gates"], dtype=np.int32)
    # Count active paths over the full expanded list.
    counts = np.array([np.count_nonzero((y @ q) % 61 == 0)
                       for q in gates.reshape(-1, 24)]).reshape(3, 26)
    return counts*61 / PLATE["paths"]


def arm_codes(x):
    residues = (np.array(CONFIG["states"], dtype=np.int64) @ np.array(x).T) % Q
    phase = np.where(residues > 254, residues-Q, residues) / Q
    return phase, phase + np.arange(-12, 14)


def envelope(phase, slope, p, rho):
    # Column 0 represents an intact aperture. Each other column masks
    # exactly one amplitude BEFORE forming the complex response.
    mask = np.column_stack([np.ones(26), 1.0-np.eye(26)])
    knots = (np.arange(8193) - 4096) / 40960.0
    peak = refined = -1.0
    where = None
    maxima = 0
    for state in range(3):
        weights = mask * (p*rho[state])[:, None]
        def angle(t):
            return math.tau * (phase[state] + t * slope[state])
        curve = np.abs(np.exp(1j * angle(knots[:, None])) @ weights)
        peak = max(peak, float(curve.max()))
        for mode, y in enumerate(curve.T):
            # This extra local search is a diagnostic, never the upper proof.
            best = int(np.argmax(y))
            if y[best] > refined:
                refined = float(y[best])
                where = [state, mode-1, float(knots[best])]
            candidates = 1 + np.flatnonzero((y[1:-1] > y[:-2]) & (y[1:-1] >= y[2:]))
            for k in candidates:
                maxima += 1
                opt = minimize_scalar(
                    lambda x: -abs(np.exp(1j * angle(x)) @ weights[:, mode]),
                    bounds=(knots[k-1], knots[k+1]), method="bounded",
                    options={"xatol": 1e-14})
                if not opt.success:
                    raise RuntimeError("local refinement failed")
                if -opt.fun > refined:
                    refined = float(-opt.fun)
                    where = [state, mode-1, float(opt.x)]
    return dict(grid_peak=peak, refined_peak=refined, refined_at=where,
                interior_maxima_examined=maxima)


def witness(design, x, rho):
    require(type(design) is dict and design.keys() == {"w", "dual"}, "design object")
    weights, rows = design["w"], design["dual"]
    require(type(weights) is list and len(weights) == 26, "taper length")
    w = [max(0.25, min(1.75, scalar(a, 0.25-1e-10, 1.75+1e-10))) for a in weights]
    amp = GAINS * w
    err = abs(math.fsum(amp) - 351.0)
    require(err <= 1e-8, "nominal budget")
    p = amp / 351
    phase, slope = arm_codes(x)
    require(isinstance(rows, list) and 1 <= len(rows) <= 100, "dual size")
    coeff, mass = [], []
    for entry in rows:
        require(type(entry) is list and len(entry) == 5, "dual row shape")
        s, f, t, theta, alpha = entry
        require(type(s) is int and s in range(3), "invalid state")
        require(type(f) is int and f in range(-1, 26), "invalid failure code")
        t, theta = scalar(t, -0.1, 0.1), scalar(theta, -7, 7)
        mass.append(scalar(alpha, 0, 1))
        coeff.append([rho[s, i]*math.cos(math.tau*(b+d*t)-theta) if i != f else 0.0
                      for i, (b, d) in enumerate(zip(phase[s], slope[s]))])
    require(abs(math.fsum(mass) - 1) <= 1e-8, "dual normalization")
    objective = np.average(coeff, axis=0, weights=mass) * GAINS / 351
    # Solve directly for w, without the checker's sort/greedy routine.
    lp = linprog(objective, A_eq=GAINS[None, :], b_eq=[351.0],
                 bounds=(0.25, 1.75), method="highs-ds",
                 options={"dual_feasibility_tolerance": 1e-10,
                          "primal_feasibility_tolerance": 1e-10})
    if not lp.success:
        raise RuntimeError("LP failure: " + lp.message)
    mu = lp.eqlin.marginals[0]
    reduced = objective - mu * GAINS
    dual = mu * 351 + np.minimum(0.25*reduced, 1.75*reduced).sum()
    if abs(dual-lp.fun) > 1e-9:
        raise RuntimeError("LP objective inconsistency")
    lower = float(lp.fun-1e-11)
    diag = envelope(phase, slope, p, rho)
    second = max(math.fsum(p * r * np.square(math.tau * line)) for line, r in zip(slope, rho))
    upper = float(diag["grid_peak"] + second / (8*40960**2) + (err/351)*rho.max() + 1e-11)
    if diag["refined_peak"] > upper:
        raise RuntimeError("refinement contradicts interpolation bound")
    return dict(**diag, dual_rows=len(rows), lower=lower, upper=upper,
                gap=upper-lower, lp_residual=float(abs(dual-lp.fun)),
                passed=bool(0 <= upper-lower <= 2e-6))



def gate_blind_design(x):
    """Optimize an ablated, unit-gain model. Return a witness for THAT model."""
    phase, slope = arm_codes(x)
    times = (np.arange(8193)-4096)/40960
    masks = np.column_stack([np.ones(26), 1.0-np.eye(26)])
    fields = np.exp(1j*math.tau*(phase[:, None, :] + times[None, :, None]*slope[:, None, :]))
    vars_w = np.ones(26)
    objective = np.r_[np.zeros(26), 1]
    eq = np.r_[GAINS, 0.0][None, :]
    constraints, tags = [], []
    floor = -1.0
    for _ in range(100):
        resp = fields @ ((GAINS*vars_w/351)[:, None] * masks)
        mag = np.abs(resp)
        best = mag.argmax(axis=1)
        added = 0
        for state in range(3):
            for col in range(27):
                k = int(best[state, col])
                if mag[state, k, col] <= floor+3e-8:
                    continue
                angle = float(np.angle(resp[state, k, col]))
                ray = np.real(fields[state, k] * np.exp(-1j*angle)) * masks[:, col]
                constraints.append(np.r_[ray*GAINS/351, -1])
                tags.append([state, col-1, float(times[k]), angle])
                added += 1
        if not added:
            weights = np.maximum(-lp.ineqlin.marginals, 0)
            mass = math.fsum(weights)
            rows = [tag+[float(lam/mass)] for tag, lam in zip(tags, weights) if lam > 0]
            return dict(w=vars_w.tolist(), dual=rows)
        lp = linprog(objective, A_ub=np.stack(constraints), b_ub=np.zeros(len(constraints)),
                     A_eq=eq, b_eq=[351], bounds=[(0.25, 1.75)]*26+[(0, None)],
                     method="highs-ds", options={"dual_feasibility_tolerance":1e-10,
                                                 "primal_feasibility_tolerance":1e-10})
        if not lp.success:
            raise RuntimeError("ungated design failed: "+lp.message)
        vars_w, floor = lp.x[:26], float(lp.fun)
    raise RuntimeError("ungated design did not converge")


def tradeoffs(x, submitted, rho):
    """Compare three tapers on the actual gated and hypothetical ungated plants."""
    phase, slope = arm_codes(x)
    unit = np.ones_like(rho)
    blind = gate_blind_design(x)
    cert = witness(blind, x, unit)
    if not cert["passed"]:
        raise RuntimeError("ungated design lacked a valid ungated certificate")
    entries = {}
    for name, w in (("flat", np.ones(26)), ("ungated_optimum", blind["w"]),
                    ("submitted", np.clip(submitted["w"], 0.25, 1.75))):
        p = GAINS*w/351
        entries[name] = {label: envelope(phase, slope, p, gains)
                         for label, gains in (("ungated", unit), ("gated", rho))}
    actual = entries["submitted"]["gated"]["refined_peak"]
    flat = entries["flat"]["gated"]["refined_peak"]
    ignore = entries["ungated_optimum"]["gated"]["refined_peak"]
    return dict(fields=entries, ungated_only_certificate=cert,
                gated_amplitude_reduction_vs_flat=1-actual/flat,
                gated_amplitude_reduction_vs_ungated_design=1-actual/ignore,
                gated_reduction_dB_vs_flat=20*math.log10(flat/actual),
                gated_reduction_dB_vs_ungated_design=20*math.log10(ignore/actual))


def assess(path, compare=False):
    out = {"score": 0}
    try:
        d = read_candidate(path)
        require(type(d["X"]) is list and len(d["X"]) == 26, "response row count")
        x = tuple(int_vector(a, 8, 0, 508) for a in d["X"])
        require(x[0] == (0,)*8 and x[1][0] == 1 and len(set(x)) == 26,
                "anchor or uniqueness condition")
        h = int_vector(d["strides"], CONFIG["frames"], 1, 254)
        out.update(replay(x, h))
        require(out["different_bins"] == 0, "inconsistent bare-array sweep")
        step_bytes = bytes(int_vector(d["steps"], PLATE["frames"], 1, 30))
        plate_bytes = serialize_plate(d["plate"])
        out.update(plate_replay(plate_bytes, step_bytes))
        require(out["plate_different_bins"] == 0, "inconsistent plate sweep")
        rho = gate_factors(plate_bytes)
        out["gate_gain_range"] = [float(rho.min()), float(rho.max())]
        out["certificate"] = witness(d["design"], x, rho)
        require(out["certificate"]["passed"], "insufficient bounds")
        if compare:
            out["gate_comparison"] = tradeoffs(x, d["design"], rho)
        out["score"] = 1
    except (ValueError, RecursionError, OverflowError, OSError) as e:
        out["reason"] = str(e)
    return out


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or (len(sys.argv) == 3 and sys.argv[-1] != "--compare"):
        raise SystemExit("Usage: python3 -B qa/independent.py reference/answer.json [--compare]")
    result = assess(sys.argv[1], "--compare" in sys.argv)
    print(json.dumps(result, allow_nan=False))
    sys.exit(1 - result["score"])
