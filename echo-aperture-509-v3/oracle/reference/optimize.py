"""Compute an outage-robust taper and a short dual witness by constraint generation."""
import numpy as np
from scipy.optimize import linprog

G = np.arange(1, 27, dtype=float)
S = float(G.sum())
TAU = 2.0 * np.pi


def solve(X, U, plate, gates):
    # Each sample and unit complex projection gives a linear epigraph constraint.
    phase = ((np.asarray(U, dtype=np.int64) @ np.asarray(X, dtype=np.int64).T + 254) % 509 - 254)/509.0
    slope = phase + (np.arange(26)-12)
    plate = np.asarray(plate, dtype=np.int64)
    q = np.asarray(gates, dtype=np.int64).reshape(-1, 24)
    rho = (61.0*np.mean((plate @ q.T) % 61 == 0, axis=0)).reshape(3, 26)
    grid = np.linspace(-0.1, 0.1, 8193)
    response = rho[:, None, :] * np.exp((1j*TAU)*(phase[:, None, :] + grid[None, :, None]*slope[:, None, :]))
    p = G/S
    lower = 0.0
    cuts, tags = [], []
    objective = np.r_[np.zeros(26), 1.0]
    bounds = list(zip(0.25*p, 1.75*p)) + [(0, None)]
    budget = np.array([np.r_[np.ones(26), 0.0]])
    for iteration in range(250):
        # Add supporting projections at all violated local peaks of each outage.
        peaks = []
        for s in range(3):
            z = response[s]*p
            total = z.sum(axis=1, keepdims=True)
            a = np.concatenate((total, total-z), axis=1)
            mag = np.abs(a)
            take = mag > lower + 5e-8
            take[1:] &= mag[1:] >= mag[:-1]
            take[:-1] &= mag[:-1] >= mag[1:]
            for k, j in zip(*np.nonzero(take)):
                peaks.append((mag[k,j], s, int(k), int(j)-1, float(np.angle(a[k,j]))))
        if not peaks:
            # Basic LP solutions have few nonzero dual weights. A normalized
            # positive mixture is valid regardless of the LP solver's tolerance.
            lam = np.maximum(-lp.ineqlin.marginals, 0.0)
            order = np.argsort(-lam)[:100]
            order = order[lam[order] > 1e-13]
            lam /= lam[order].sum()
            dual = [tags[i]+[min(float(lam[i]),1.0)] for i in order]
            return {"w": np.clip(p*S/G,0.25,1.75).tolist(), "dual": dual}
        for _, s, k, f, theta in sorted(peaks, reverse=True)[:140]:
            c = rho[s] * np.cos(TAU*(phase[s]+grid[k]*slope[s])-theta)
            if f >= 0:
                c[f] = 0.0
            cuts.append(np.r_[c, -1.0])
            tags.append([s, f, float(grid[k]), theta])
        lp = linprog(objective, A_ub=np.asarray(cuts), b_ub=np.zeros(len(cuts)),
                     A_eq=budget, b_eq=[1.0], bounds=bounds, method="highs-ds",
                     options={"primal_feasibility_tolerance":1e-9,
                              "dual_feasibility_tolerance":1e-9})
        if not lp.success:
            raise RuntimeError(lp.message)
        p, lower = lp.x[:-1], lp.fun
    raise RuntimeError("Exchange did not converge")
