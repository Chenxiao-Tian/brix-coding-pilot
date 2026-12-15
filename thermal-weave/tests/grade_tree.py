"""Check a binary thermal design and its covering proof, without a reference optimum."""

import numpy as np
from scipy.linalg import cho_factor, cho_solve


class Reject(Exception):
    """Malformed submission, failed certificate, or invalid numerical result."""


_TOL = 2e-7
_QUOTA = 18
_GROUPS = 36


def _require(condition, message):
    if not condition:
        raise Reject(message)


def _vector(seq, size, name):
    _require(type(seq) is list and len(seq) == size and
             all(type(t) in (float, int) for t in seq), f"invalid {name}")
    v = np.asarray(seq, dtype=float)
    _require(np.isfinite(v).all(), f"nonfinite {name}")
    return v


def _parse_tree(tree):
    path = np.full(_GROUPS, -1, dtype=np.int8)
    leaves = []

    def visit(node, depth, needed):
        if type(node) is list:
            _require(len(node) == 3, "branch must have two children")
            g, left, right = node
            _require(type(g) is int and 0 <= g < _GROUPS and path[g] == -1,
                     "invalid or repeated branch group")
            path[g] = 0
            visit(left, depth + 1, needed)
            path[g] = 1
            visit(right, depth + 1, needed - 1)
            path[g] = -1
            return
        _require(len(leaves) < 2000, "more than 2000 terminal leaves")
        if 0 <= needed <= _GROUPS - depth:
            _require(type(node) is dict and node.keys() == {"z", "w"},
                     "feasible path needs exactly z and w")
            z = _vector(node["z"], _GROUPS, "z")
            w = _vector(node["w"], 4, "w")
            _require(np.all((0 <= z) & (z <= 1)), "z outside [0,1]")
            _require(np.all((0 <= w) & (w <= 1)) and abs(w.sum() - 1.) <= 1e-8,
                     "invalid scenario weights")
            leaves.append((depth, path.copy(), z, w / w.sum()))
        else:
            _require(node is None, "infeasible terminal must be null")
            leaves.append((depth, None, None, None))

    visit(tree, 0, _QUOTA)
    return leaves


def _solve(A, rhs):
    return cho_solve(cho_factor(A, lower=True, check_finite=False), rhs,
                     check_finite=False)


def _at(K, sites, c, x):
    A = K.copy()
    np.add.at(A, (sites, sites), c * np.column_stack((1. - x, x)))
    return A


def _condense(K, b, sites, c):
    # Eliminate all non-site rows in one Cholesky solve with multiple RHS.
    active, indices = np.unique(sites, return_inverse=True)
    rest = np.setdiff1d(np.arange(len(b)), active)
    B = K[np.ix_(rest, active)]
    C = _solve(K[np.ix_(rest, rest)], np.column_stack((b[rest], B)))
    S = K[np.ix_(active, active)] - B.T @ C[:, 4:]
    p = b[active] - B.T @ C[:, :4]
    offset = (b[rest] * C[:, :4]).sum(axis=0)
    return S, p, indices.reshape(sites.shape), c, offset


def _loss(model, x):
    S, p, idx, c, offset = model
    y = _solve(_at(S, idx, c, x), p)
    return 1000. * (offset + (p * y).sum(axis=0)), y


def _lower(model, path, z, w):
    # K(z)U=b turns the quadratic certificate into its value at z plus
    # a linear function of x-z. Only the temperatures at sites enter the slope.
    _, _, idx, c, _ = model
    losses, y = _loss(model, z)
    q = (y * y) @ w
    slope = (1000. * c) * (q[idx[:, 0]] - q[idx[:, 1]])
    free = np.flatnonzero(path < 0)
    x = (path == 1).astype(float)
    need = _QUOTA - int(x.sum())
    x[free[np.argsort(slope[free])[:need]]] = 1.
    bound = float(losses @ w + slope @ (x - z))
    _require(np.isfinite(bound), "nonfinite bound")
    return bound, x


def _grade(K, b, sites, c, design):
    _require(type(design) is dict and design.keys() == {"choice", "loss", "tree"},
             "design must contain exactly choice, loss, tree")
    choice = design["choice"]
    _require(type(choice) is list and len(choice) == _GROUPS and
             all(type(t) is int and t in (0, 1) for t in choice) and sum(choice) == _QUOTA,
             "choice must contain 18 ones and 18 zeros")
    x = np.asarray(choice, dtype=float)
    reported = _vector(design["loss"], 4, "loss")
    leaves = _parse_tree(design["tree"])

    K, b = np.asarray(K, dtype=float), np.asarray(b, dtype=float)
    sites, c = np.asarray(sites), float(c)
    _require(K.shape == (576, 576) and b.shape == (576, 4) and
             np.isfinite(K).all() and np.isfinite(b).all() and
             sites.shape == (_GROUPS, 2) and sites.dtype.kind in "iu" and
             np.all((sites >= 0) & (sites < len(K))) and np.isfinite(c) and c > 0.,
             "invalid thermal instance")

    # Evaluate the candidate directly on the full system.
    U = _solve(_at(K, sites, c, x), b)
    actual = 1000. * (b * U).sum(axis=0)
    error = float(np.max(np.abs(actual - reported)))
    _require(error <= _TOL, "reported loss differs by more than 2e-7")
    worst = float(actual.max())
    model = _condense(K, b, sites, c)
    spot = float(np.max(np.abs(actual - _loss(model, x)[0])))
    _require(spot <= 1e-9, "inconsistent condensed loss")

    lower = np.inf
    feasible = 0
    for j, (_, path, z, w) in enumerate(leaves, 1):
        if path is None:
            continue
        feasible += 1
        bound, minimizing_x = _lower(model, path, z, w)
        _require(worst - bound <= _TOL, f"insufficient lower bound at leaf {j}")
        if bound < lower:
            lower = bound
            tight = z, w, minimizing_x
    _require(feasible, "tree lacks feasible leaves")

    # Re-evaluate the weakest certificate directly, including the quadratic term.
    z, w, minimizing_x = tight
    U = _solve(_at(K, sites, c, z), b)
    residual = 2. * b - _at(K, sites, c, minimizing_x) @ U
    direct = float(1000. * (residual * U).sum(axis=0) @ w)
    _require(abs(direct - lower) <= 1e-9, "inconsistent condensed bound")
    return dict(loss=actual.tolist(), worst=worst, lower=lower, gap=worst - lower,
                leaves=len(leaves), max_depth=max(L[0] for L in leaves),
                feasible_leaves=feasible, null_leaves=len(leaves) - feasible,
                loss_error=error, spot_error=max(spot, abs(direct - lower)))


def grade(K, b, sites, c, design):
    """Return checked statistics. All failures raise Reject."""
    try:
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            return _grade(K, b, sites, c, design)
    except Reject:
        raise
    except Exception as exc:
        raise Reject(f"cannot check design ({type(exc).__name__})") from exc
