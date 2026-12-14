"""Public QTR-03 verifier. Run from the task root with

    python3 tests/check.py path/to/result.json

The only output is a JSON report on stdout. Exit 0 means the submission
passed. Exit 1 means rejection or a verification error. This script reads
the four public inputs and the submitted JSON, with no stored solution.
"""
import sys
sys.dont_write_bytecode = True

import json
import math
from decimal import Decimal
from pathlib import Path

import numpy as np
from independent import force_method, validate

ROOT = Path(__file__).resolve().parent / "data"
KEYS = set("losses ports tones angles delays drifts wiring envelope choice factor residual cuts".split())
MAX_BYTES = 8 * 1024 * 1024
FORCE_TOL = 2e-5
GAP_TOL = 2e-6


class Reject(Exception):
    """The submission did not satisfy the published contract."""


def check(test, message):
    if not test:
        raise Reject(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        check(key not in result, "duplicate key")
        result[key] = value
    return result


def items(value, count, name):
    check(type(value) is list and len(value) == count, name + " length")
    return value


def integer(value, lo, hi, name):
    check(type(value) is int and lo <= value <= hi, name + " integer range")
    return value


def real(value, name):
    check(type(value) in (int, float) and math.isfinite(value), name + " must be finite numeric")
    return value


def parse_float(token):
    value = real(float(token), "number")
    check(value != 0 or Decimal(token).is_zero(), "number underflows binary64")
    return value


def array(value, shape, name):
    def descend(y, rest):
        if not rest:
            return real(y, name)
        return [descend(ch, rest[1:]) for ch in items(y, rest[0], name)]

    return np.array(descend(value, shape), dtype=float)


def load(path):
    check(path.is_file() and not path.is_symlink(), "missing or invalid result.json")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    check(len(raw) <= MAX_BYTES, "result exceeds 8 MiB")
    result = json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                        parse_float=parse_float, parse_constant=parse_float)
    check(type(result) is dict and set(result) == KEYS, "wrong result keys")
    return result


def survey(r, b):
    """Reconstruct transfer matrices and compare the two rank-four subspaces."""
    data = json.loads((ROOT / "survey.json").read_text(encoding="utf-8"))
    m, n = len(b["bars"]), len(data["sites"])
    losses = {}
    for pair in items(r["losses"], 8, "losses"):
        i, loss = items(pair, 2, "loss pair")
        integer(i, 0, m - 1, "bar")
        integer(loss, 15, 35, "loss")
        check(i > max(losses, default=-1), "losses must be strictly ordered")
        losses[i] = loss
    ports = [integer(p, 0, len(data["mass"]) - 1, "port") for p in items(r["ports"], 4, "ports")]
    check(ports == sorted(set(ports)) and set(ports) <= set(data["ports"]), "port selection")
    angles = [integer(x, -24, 24, "angle") for x in items(r["angles"], n, "angles")]
    delays = [integer(x, -7500, 7500, "delay") for x in items(r["delays"], n, "delays")]
    drift = [integer(x, -40, 40, "drift") for x in items(r["drifts"], n, "drifts")]
    check(angles[0] == delays[0] == drift[0] == 0, "reference site")
    rows, chan, gains = [], [], []
    for j, pair in enumerate(items(r["wiring"], 2*n, "wiring")):
        c, g = items(pair, 2, "wiring pair")
        integer(c, -1, 2*n - 1, "channel")
        integer(g, -135, 135, "gain")
        if c == -1:
            check(g == 0, "bad-row marker")
            continue
        check(abs(g) >= 65, "gain magnitude")
        rows.append(j)
        chan.append(c)
        gains.append(g)
    check(len(chan) == len(set(chan)) == 2*n-2 and 0 in chan and gains[chan.index(0)] == 100,
          "wiring bijection or reference gain")
    check(len({i // 2 for i in chan}) == n, "unobserved site")

    xy = np.array(b["xy"])
    free = np.setdiff1d(np.arange(xy.size), b["fixed"])
    J = np.eye(xy.size)[:, free]
    C, flex = [], []
    for i, (a, z, ea) in enumerate(b["bars"]):
        v = xy[z] - xy[a]
        h = np.linalg.norm(v)
        C.append(v @ (J[2*z:2*z+2] - J[2*a:2*a+2]) / h)
        flex.append(h / (ea * (1 - losses.get(i, 0) * .01)))
    C, flex = np.array(C), np.array(flex)
    K = C.T @ (C / flex[:, None])
    M = np.diag(np.array(data["mass"])[free])
    pickup = []
    for c, g in zip(chan, gains):
        j = c // 2
        angle = np.deg2rad(angles[j] * .5) + np.pi / 2 * (c % 2)
        node = data["sites"][j]
        pickup.append((g / 100) * (np.cos(angle)*J[2*node] + np.sin(angle)*J[2*node+1]))
    count = len(data["Hz"])
    tones = [integer(x, 0, count-1, "tone") for x in items(r["tones"], count, "tones")]
    check(sorted(tones) == list(range(count)), "spectrum index permutation")
    with np.load(ROOT / "spectra.npz", allow_pickle=False) as archive:
        Y = archive["Y"][np.argsort(tones)][:, rows][:, :, rows]
    error = 0.
    for h, time, A in zip(data["Hz"], data["elapsed"], Y, strict=True):
        w = 2 * math.pi * h
        u = np.linalg.solve(K - w*w*M + 1j*w*(data["alpha"]*M + data["beta"]*K), J[ports].T)
        tau = 1.e-5 * np.array(delays) + 1.e-6 * time * np.array(drift)
        F = (pickup @ u) * np.exp(-1j*w*tau[np.array(chan)//2])[:, None]
        B, singular, _ = np.linalg.svd(F, full_matrices=False)
        eig, V = np.linalg.eigh(A)
        check(singular[-1] > 1e-12*singular[0] and eig[-4] > 1e-12*eig[-1]
              and eig[-5] < 1e-10*eig[-1], "rank test")
        V = V[:, -4:]
        distance = float(np.linalg.norm(B @ B.conj().T - V @ V.conj().T))
        check(math.isfinite(distance), "nonfinite subspace distance")
        error = max(error, distance)
    check(error <= 2e-6, "survey projector error %.9g exceeds 2e-6" % error)
    return dict(losses=losses, C=C, flex=flex, free=free, error=error)


def mechanics(b, fit):
    """Compute envelopes, dead forces and a self-stress basis for every state."""
    R = np.asarray(validate(ROOT, fit["losses"])["envelope"])
    C = fit["C"]
    dead = np.ravel(b["dead"])[fit["free"]]
    systems = []
    for outage in b["outages"]:
        idx = np.arange(len(C)) != outage
        influence, _, _ = force_method(C, fit["flex"], np.zeros((len(C), 3)), outage)
        D = influence @ dead
        Q = np.linalg.qr(C[idx], mode="complete")[0]
        N = Q[:, C.shape[1]:]
        systems.append((idx, C[idx], D, N))
    return R, systems


def verify_envelope(r, R, outages):
    val = array(r["envelope"], R.shape, "envelope")
    gap = abs(val - R)
    for i, outage in enumerate(outages):
        if outage >= 0:
            check(not np.any(val[i, :, outage]), "deleted force")
    check(gap.max() <= FORCE_TOL, "continuous envelope max error %.9g kN" % gap.max())
    return float(gap.max())


def primal(r, R, systems, base, add):
    """Check the lower-bound witness before and after projection."""
    y = real(r["factor"], "factor")
    check(y >= 0, "negative factor")
    choice = [integer(x, 0, 3, "option") for x in items(r["choice"], 12, "choice")]
    cap = base + add[np.arange(12), choice].sum(0)
    residual = array(r["residual"], (7, 91), "residual")
    error, excess = 0., 0.
    for s, (idx, C, D, N) in enumerate(systems):
        full = residual[s]
        check(not np.any(full[~idx]), "deleted residual")
        v = full[idx]
        # The zero live state is always present. Check its finite bounds
        # before multiplying the residual by any geometry or basis matrix.
        g0 = D[idx] + v
        check(np.all(g0 <= cap[0, idx] + FORCE_TOL)
              and np.all(-g0 <= cap[1, idx] + FORCE_TOL), "unloaded yield violation")
        imbalance = float(abs(C.T @ v).max())
        check(imbalance <= FORCE_TOL, "residual equilibrium")
        error = max(error, imbalance)
        for w in (v, N @ (N.T @ v)):
            g = D[idx] + w
            top = (g + y*R[s, 1, idx] - cap[0, idx]).max()
            bot = (-g - y*R[s, 0, idx] - cap[1, idx]).max()
            check(top <= FORCE_TOL and bot <= FORCE_TOL, "yield violation in state %d" % s)
            excess = max(excess, float(top), float(bot))
    return error, excess


def weights(r, R, systems, base, add):
    """Convert every valid dual certificate into an affine bound on orders."""
    cuts = r["cuts"]
    check(type(cuts) is list and 1 <= len(cuts) <= 512, "certificate count")
    constants, slopes = [], []
    for triple in cuts:
        s, pp, qq = items(triple, 3, "certificate")
        integer(s, 0, 6, "state")
        idx, _, D, N = systems[s]
        W = array([pp, qq], (2, 91), "weights")
        check(np.all((W >= 0) & (W <= 1)) and not W[:, ~idx].any(),
              "weight sign, range or deletion")
        p, q = W[:, idx]
        diff = p - q
        err = N @ (N.T @ diff)
        check(np.max(abs(err)) <= 1.e-9, "dual subspace")

        def denom(W):
            return W[0] @ R[s, 1] - W[1] @ R[s, 0]

        check(abs(denom(W) - 1) <= 2.e-7, "dual normalization")
        common = np.minimum(p, q)
        W[:, idx] = common + np.maximum([diff-err, err-diff], 0)
        den = denom(W)
        check(den > 0 and np.isfinite(den), "corrected normalization")
        W /= den
        constants.append((W * base).sum() - (W[0] - W[1]) @ D)
        slopes.append(np.einsum("ij,abij->ab", W, add))
    return np.asarray(constants), np.asarray(slopes)


def prove_cover(const, slopes, threshold):
    """Verify that every order has at least one bound below the threshold.

    A partial order can be closed if a cut works even after maximizing
    its contribution over each remaining lot independently. Otherwise
    split another lot and repeat until all orders have been checked.
    """
    best = slopes.max(2)
    order = np.argsort(-np.ptp(slopes, axis=2).sum(0))
    scores = const + best.sum(1)
    delta = slopes - best[:, :, None]
    visited, max_cover = 0, -np.inf
    stack = [(0, scores)]
    while stack:
        level, x = stack.pop()
        if x.min() <= threshold:
            visited += 4**(12-level)
            max_cover = max(max_cover, float(x.min()))
            continue
        check(level < 12, "uncovered order in global dual proof")
        nextvals = delta[:, order[level], :].T + x
        stack.extend((level + 1, z) for z in nextvals)
    check(visited == 4**12, "internal coverage error")
    return visited, max_cover


def verify(r):
    bridge = json.loads((ROOT / "bridge.json").read_text(encoding="utf-8"))
    fit = survey(r, bridge)
    R, systems = mechanics(bridge, fit)
    env = verify_envelope(r, R, bridge["outages"])
    with np.load(ROOT / "inventory.npz", allow_pickle=False) as data:
        base, add = data["base"], data["add"]
    eq, violation = primal(r, R, systems, base, add)
    const, slopes = weights(r, R, systems, base, add)
    count, ceiling = prove_cover(const, slopes, r["factor"] + GAP_TOL)
    return dict(projector_error=fit["error"], envelope_max_error_kN=env,
                equilibrium_max_error_kN=eq, yield_excess_kN=violation,
                orders_covered=count, n_cuts=len(const),
                factor=r["factor"], cover_ceiling=ceiling)


def main():
    try:
        check(len(sys.argv) == 2, "usage: python3 tests/check.py path/to/result.json")
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            ans = verify(load(Path(sys.argv[1])))
        print(json.dumps(dict(reward=1, **ans), sort_keys=True, allow_nan=False))
        return 0
    except (Reject, ValueError, ArithmeticError, RecursionError, OSError, np.linalg.LinAlgError) as exc:
        print(json.dumps(dict(reward=0, reason=str(exc)[:300])))
        return 1


if __name__ == "__main__":
    sys.exit(main())
