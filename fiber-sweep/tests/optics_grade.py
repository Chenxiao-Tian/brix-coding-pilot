"""Independent continuous-band verifier for the polarization challenge.

The envelope checks use autocorrelation, interpolation bounds and adaptive
bisection. The dual check uses weighted ridge least squares. No reference
filter, phase table, or extremum list is embedded in this module.

Bounds refer to the trigonometric polynomials in real arithmetic. Code uses
binary64 numerical evaluation, not outward-rounded interval arithmetic.
"""
import numpy as np

_BAND_TOL = 2e-9


def _projectors(axes):
    """Build projectors as outer products of normalized Jones spinors."""
    polar, azimuth = np.deg2rad(np.asarray(axes, dtype=float)).T
    spin = np.stack([np.cos(polar * 0.5),
                     np.sin(polar * 0.5) * np.exp(1j * azimuth)], axis=1)
    return spin[:, :, None] * spin.conj()[:, None, :]


def _channel(P, phases, step_ps):
    """Return channel taps and a polynomial whose norm on the circle is DGD.

    If U is the previous prefix, replacing U by H U increments i U* U'
    by U* P U, since i H* H' = P. Keep the nonnegative powers of z in
    this Hermitian Laurent polynomial. Negative powers are adjoints.
    """
    n = len(P)
    prefix = np.eye(2, dtype=complex)[None, ...]
    Q = np.zeros((n, 2, 2), complex)
    for projector, phase in zip(P, phases, strict=True):
        slow = projector @ prefix
        left = prefix.conj().swapaxes(1, 2)
        size = len(prefix)
        for lag in range(size):
            Q[lag] += (left[:size-lag] @ slow[lag:]).sum(axis=0)
        out = np.zeros((size+1, 2, 2), complex)
        out[:-1] += prefix - slow
        out[1:] += np.exp(-1j * phase) * slow
        prefix = out
    # For Hermitian Q the squared eigenvalue separation is
    # (Q00-Q11)^2 + 4 |Q01|^2. Multiplying both entries by the
    # same z**(n-1) removes negative powers without changing their norm.
    Q = np.concatenate([Q[:0:-1].conj().swapaxes(1, 2), Q])
    gap = np.stack([Q[:, 0, 0] - Q[:, 1, 1], 2 * Q[:, 0, 1]], axis=1)
    return prefix, step_ps * gap


def _curvature(V):
    """Bound the absolute second derivative of ||sum_j V_j z**j||²."""
    # At positive lag k, the kth Fourier coefficient is
    # sum_j <V_j,V_{j+k}>. The negative lag has conjugate magnitude.
    cap = sum(2*k*k * abs(np.vdot(V[:-k], V[k:])) for k in range(1, len(V)))
    if not np.isfinite(cap):
        raise ArithmeticError("nonfinite curvature")
    return float(cap)


def _band(V, lo, hi, *, sign, sqrt=False, tol=_BAND_TOL):
    """Return an enclosure (lower, upper) for a single minimum or maximum.

    On an interval of width h the absolute error of linear interpolation
    is bounded by ||f''||_infinity h² / 8. Every endpoint gives a witness.
    Split only intervals whose ceiling could improve that witness by more
    than tol, converting squared DGD to DGD before applying the tolerance.
    """
    cap = _curvature(V)
    powers = np.arange(len(V))
    def evaluate(x):
        y = np.exp(-1j * np.outer(x, powers)) @ V
        val = np.sum(y.real**2 + y.imag**2, axis=1)
        if not np.isfinite(val).all():
            raise ArithmeticError("nonfinite band evaluation")
        return sign * val

    knots = np.linspace(lo, hi, max(64, 6 * len(V))+1)
    y = evaluate(knots)
    best = float(y.max())
    a, b = knots[:-1], knots[1:]
    fa, fb = y[:-1], y[1:]
    saved = -np.inf
    for _ in range(60):
        roof = np.maximum(fa, fb) + cap * (b-a)**2 * 0.125
        if sqrt:
            edge = np.sqrt(max(sign * best, 0.0)) + sign * tol
            cutoff = sign * max(0.0, edge)**2
            if sign == -1:
                roof = np.minimum(roof, 0.0)
        else:
            cutoff = best + tol
        take = roof > cutoff
        if not take.all():
            saved = max(saved, float(roof[~take].max()))
        if not take.any():
            bounds = np.sort(sign * np.array([best, max(best, saved)]))
            if sqrt:
                bounds = np.sqrt(np.maximum(bounds, 0.0))
            return tuple(float(v) for v in bounds)
        a, b, fa, fb = a[take], b[take], fa[take], fb[take]
        c = (a+b) * 0.5
        fc = evaluate(c)
        best = max(best, float(fc.max()))
        a, b = np.r_[a, c], np.r_[c, b]
        fa, fb = np.r_[fa, fc], np.r_[fc, fb]
    raise ArithmeticError("continuous envelope did not converge")


def _residual(X, J, d):
    """Polynomial representation of (X - z**d J*) / sqrt(2) up to phase."""
    low = min(0, d - len(J) + 1)
    high = max(len(X) - 1, d)
    E = np.zeros((high - low + 1, 2, 2), complex)
    E[-low:len(X)-low] += X
    E[d+1-len(J)-low:d+1-low] -= J[::-1].conj().swapaxes(1, 2)
    return E.reshape(len(E), 4) / np.sqrt(2.0)


def _dual(channels, atoms, d, taps, eta):
    """Compute the minimum mean loss against a submitted probability law.

    The same complex tap basis applies to all four matrix entries. Append
    sqrt(eta) I to that weighted design, and solve all four right-hand
    sides by SVD. The squared residual already includes the tap penalty.
    """
    states, x, w = np.asarray(atoms, dtype=float).T
    w = w / w.sum()
    rows = channels[states.astype(int)]
    powers = np.exp(-1j * np.outer(x, np.arange(rows.shape[1])))
    J = np.einsum("at,atij->aij", powers, rows)
    target = np.exp(-1j*d*x)[:, None, None] * J.conj().swapaxes(1, 2)
    basis = np.exp(-1j * np.outer(x, np.arange(taps)))
    root_w = np.sqrt(w)[:, None]
    design = np.vstack([root_w * basis, np.sqrt(eta) * np.eye(taps)])
    rhs = np.vstack([root_w * target.reshape(len(w), 4), np.zeros((taps, 4))])
    coef = np.linalg.lstsq(design, rhs, rcond=None)[0]
    resid = design @ coef - rhs
    return float(np.vdot(resid, resid).real / 2)


def grade(axes, config, answers):
    """Compute DGD extrema and per-delay primal / dual results.

    The calling parser handles all schema, sign, index and support checks.
    DGD axes are [state, band, min/max] in ps. The returned primal is the
    upper edge of a numerical enclosure. The dual is independent of the
    submitted taps, including when those taps do not minimize the mean.
    """
    projectors = _projectors(axes)
    bands = config["bands"]
    states = [_channel(projectors, phases, config["step_ps"])
              for phases in config["phases"]]
    channels = np.stack([J for J, _ in states])
    dgd = np.empty((len(states), len(bands), 2))
    for s, (_, vector) in enumerate(states):
        for b, (lo, hi) in enumerate(bands):
            for j, sign in enumerate((-1, 1)):
                low, high = _band(vector, lo, hi, sign=sign, sqrt=True)
                dgd[s, b, j] = (low + high) * 0.5
    diagnostics = []
    if not answers:
        return dgd, diagnostics
    eta, taps = config["eta"], config["taps"]
    for d, answer in zip(config["delays"], answers, strict=True):
        X = np.asarray(answer["real"]) + 1j * np.asarray(answer["imag"])
        penalty = 0.5 * eta * np.vdot(X, X).real
        enclosures = [_band(_residual(X, J, d), lo, hi, sign=1)
                      for J in channels for lo, hi in bands]
        lower, upper = np.max(enclosures, axis=0) + penalty
        dual = _dual(channels, answer["atoms"], d, taps, eta)
        if not np.isfinite([lower, upper, dual]).all():
            raise ArithmeticError("nonfinite equalizer score")
        diagnostics.append(dict(primal=float(upper), dual=dual,
                                bracket_width=float(upper - lower)))
    return dgd, diagnostics
