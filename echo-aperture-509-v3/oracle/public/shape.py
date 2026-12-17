"""Continuous-band robust taper certificate. Only NumPy and the standard library."""
import math
import numpy as np

N = 26
G = np.arange(1, N+1, dtype=np.float64)
S = 351.0
TAU = 2.0 * math.pi
M = 8192
H = 0.2/M
GAP = 2.0e-6


def _num(x, where):
    if type(x) not in (int, float) or not -1e10 <= x <= 1e10:
        raise ValueError(f"{where} must be a finite JSON number of magnitude <= 1e10")
    return float(x)


def _ray(s, f, t, theta, phase, slope):
    c = np.cos(TAU * (phase[s] + slope[s]*t) - theta)
    if f >= 0:
        c[f] = 0.0
    return c


def _minimum(c):
    # Minimize the mixture of real projections over feasible normalized amplitudes.
    x = 0.25*G/S
    left = 0.75
    for i in np.argsort(c):
        z = min(left, 1.5*G[i]/S)
        x[i] += z
        left -= z
    return float(c @ x)


def check(X, U, design, plate, gates):
    """Check the stage II object for a previously validated integer calibration."""
    if type(design) is not dict or set(design) != {"w", "dual"}:
        raise ValueError("design must have exactly the keys w and dual")
    w = design["w"]
    if type(w) is not list or len(w) != N:
        raise ValueError("w must be a list of 26 numbers")
    w = np.array([_num(z, "w entry") for z in w])
    if np.any(w < 0.25-1e-10) or np.any(w > 1.75+1e-10):
        raise ValueError("w outside box")
    # Snap roundoff to the box. Correcting the remaining budget residual costs
    # at most its absolute normalized value times the largest gate amplitude.
    w = np.clip(w, 0.25, 1.75)
    err = abs(float(G @ w)-S)
    if err > 1e-8:
        raise ValueError("weighted w sum differs from 351 by more than 1e-8 after clipping")
    p = G*w/S
    phase = ((np.asarray(U, dtype=np.int64) @ np.asarray(X, dtype=np.int64).T + 254) % 509 - 254)/509.0
    slope = phase + (np.arange(N)-12)
    # Every opposite pair contributes either zero or two equal zero-slot paths.
    codes = np.asarray(plate, dtype=np.int64)
    gate = np.asarray(gates, dtype=np.int64)
    rho = 61.0 * np.mean((gate @ codes.T) % 61 == 0, axis=2)
    dual = design["dual"]
    if type(dual) is not list or not 1 <= len(dual) <= 100:
        raise ValueError("dual must contain 1 to 100 rows")
    c = np.zeros(N)
    weights = []
    for row in dual:
        if type(row) is not list or len(row) != 5:
            raise ValueError("each dual row must be [s,f,t,theta,lambda]")
        s, f = row[:2]
        if type(s) is not int or not 0 <= s <= 2 or type(f) is not int or not -1 <= f <= 25:
            raise ValueError("invalid state or outage in dual")
        t, theta, lam = (_num(q, "dual entry") for q in row[2:])
        if not (-0.1 <= t <= 0.1 and -7.0 <= theta <= 7.0 and 0.0 <= lam <= 1.0):
            raise ValueError("invalid t, angle or weight in dual")
        c += lam * rho[s] * _ray(s, f, t, theta, phase, slope)
        weights.append(lam)
    total = math.fsum(weights)
    if abs(total-1.0) > 1e-8:
        raise ValueError("dual weights must sum to one within 1e-8")
    lower = _minimum(c / total) - 1e-11

    grid = np.linspace(-0.1, 0.1, M+1)[:, None]
    peak = 0.0
    curvature = 0.0
    for b, d, gain in zip(phase, slope, rho):
        z = np.exp((1j*TAU) * (b + grid*d)) * (p*gain)
        full = z.sum(axis=1, keepdims=True)
        peak = max(peak, float(np.abs(full).max()), float(np.abs(full-z).max()))
        curvature = max(curvature, float((p*gain) @ (TAU*d)**2))
    padding = curvature*H**2/8 + err/S * float(rho.max()) + 1e-11
    upper = peak + padding
    gap = upper - lower
    return {"passed": bool(0.0 <= gap <= GAP), "grid_peak": peak, "upper_padding": padding,
            "upper": upper, "lower": lower, "gap": gap, "dual_rows": len(dual)}
