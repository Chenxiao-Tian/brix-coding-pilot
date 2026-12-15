"""Independent check using augmented exponentials and a cyclic block system."""
import numpy as np
from scipy.linalg import expm, expm_frechet, lu_factor, lu_solve
from scipy.sparse import coo_matrix


def _incidence(n):
    # Rows are nodes, columns are horizontal edges followed by vertical
    # edges. Omit the ground row, leaving one nonzero for each boundary leg.
    rows, cols, signs = [], [], []
    split = n * (n + 1)
    for i in range(n):
        for j in range(n):
            left = i * (n + 1) + j
            up = split + i * n + j
            rows.extend([i * n + j] * 4)
            cols.extend([left, left + 1, up, up + n])
            signs.extend([1., -1., 1., -1.])
    return coo_matrix((signs, (rows, cols)), shape=(n*n, 2*split)).tocsr()


def solve(cfg, H, V, choice):
    """Return the transient observables and conductance derivatives."""
    n = cfg["n"]
    m = n * n
    D = _incidence(n)
    g = np.concatenate([np.ravel(H), np.ravel(V)]).astype(float)
    K = (D.multiply(g) @ D.T).toarray()
    K.flat[::m + 1] += cfg["ground"]
    active = np.zeros(m)
    for pair, pick in zip(cfg["sites"], choice):
        active[pair[pick]] += cfg["link"]
    capacities = np.asarray(cfg["capacity"])
    S = len(cfg["quanta"])
    p = [np.asarray(v) / sum(v) for v in cfg["loads"]]
    weights = np.concatenate(p[1:] + p[:1]) / S
    # Each unknown block is the actual end temperature, with no C scaling.
    # Block row s enforces T_s - F_s T_{s-1} = b_s, wrapping at the start.
    system = np.eye(m*S, order="F")
    rhs = np.empty(m*S)
    matrices = []
    transitions = []
    for s, ticks in enumerate(cfg["quanta"]):
        M = np.zeros((m+1, m+1))
        M[:m, :m] = -K - np.diag(cfg["flow"][s] * active)
        M[:m, m] = cfg["watts"][s] * p[s]
        M[:m] *= (cfg["period_step"] / capacities)[:, None]
        step = expm(M)
        matrices.append(M * ticks)
        transitions.append(step)
        full = np.linalg.matrix_power(step, ticks)
        prev = (s - 1) % S
        system[s*m:(s+1)*m, prev*m:(prev+1)*m] -= full[:m, :m]
        rhs[s*m:(s+1)*m] = full[:m, m]
    lu = lu_factor(system, overwrite_a=True)
    ends = lu_solve(lu, rhs).reshape(S, m)
    dual = lu_solve(lu, weights, trans=1).reshape(S, m)
    sensor = weights @ ends.ravel()

    samples = []
    gradient = np.zeros_like(K)
    for s, ticks in enumerate(cfg["quanta"]):
        start = np.append(ends[s-1], 1.)
        y = start
        for _ in range(ticks):
            y = transitions[s] @ y
            samples.append(y[:-1])
        # dJ_s = [dual_s,0]^T d(exp(ticks*M)) [T_{s-1},1].
        # The adjoint of the exponential's Frechet derivative at X is
        # its Frechet derivative at X^T. Apply the row scaling of dM last.
        seed = np.outer(np.append(dual[s], 0.), start)
        F = expm_frechet(matrices[s].T, seed, compute_expm=False)
        gradient -= (ticks * cfg["period_step"] / capacities)[:, None] * F[:m, :m]

    # diag(D^T gradient D) gives all derivatives, including the corner legs.
    edge = np.asarray(D.multiply(gradient @ D).sum(axis=0)).ravel()
    h, v = np.split(edge, 2)
    samples = np.asarray(samples)
    flat = np.flatnonzero(samples.max() - samples.ravel() <= 1.e-10)[0]
    tick, node = divmod(int(flat), m)
    return {"ends": ends.tolist(), "sensor": float(sensor),
            "peak": [tick + 1, node, float(samples[tick, node])],
            "gh": h.reshape(n, n+1).tolist(),
            "gv": v.reshape(n+1, n).tolist()}
