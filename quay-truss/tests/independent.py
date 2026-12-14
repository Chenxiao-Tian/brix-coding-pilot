"""Independent reviewer calculation. No code imported from the submission or oracle.

All envelope brackets below concern the piecewise cubics defined by the
computed double precision samples. They are numerical cross-checks, not
machine-verified outward-rounded interval arithmetic.
"""
from __future__ import annotations

import numpy as np


def coefficients(samples):
    """Cubic Bernstein control vectors from samples at (0, 1/3, 2/3, 1)."""
    t = np.arange(4, dtype=float) / 3
    basis = np.stack(((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3), axis=1)
    return np.einsum('ij,pjmd->pmid', np.linalg.inv(basis), samples, optimize=True)


def halve(b):
    """Both children from the de Casteljau triangle at t = 1/2."""
    b1 = (b[:, :-1] + b[:, 1:]) * 0.5
    b2 = (b1[:, :-1] + b1[:, 1:]) * 0.5
    mid = (b2[:, 0] + b2[:, 1]) * 0.5
    left = np.stack((b[:, 0], b1[:, 0], b2[:, 0], mid), axis=1)
    right = np.stack((mid, b2[:, 1], b1[:, 2], b[:, 3]), axis=1)
    return np.concatenate((left, right))


def bound(pieces, ctrl, sign, tol):
    """Enclose max sign*F separately for every bar, for F = p + u*q + v*r.

    ctrl has dimensions (piece, bar, 4, 3), pieces is (piece, 2).
    The support function sign*p + hypot(q,r) is convex in its three inputs.
    As a Bernstein polynomial is a convex combination of its control vectors,
    its maximum cannot exceed their largest support value. Endpoint evaluations
    yield feasible lower bounds. Bisection discards a piece for a specific bar
    only if even its upper bound is within tol of that bar's incumbent or below.
    """
    assert sign in (-1, 1) and tol > 0
    npiece, nbar, nc, nf = ctrl.shape
    assert (nc, nf) == (4, 3) and pieces.shape == (npiece, 2)
    assert np.isfinite(ctrl).all()
    ids = np.tile(np.arange(nbar), npiece)
    ix = np.repeat(np.arange(npiece), nbar)
    brackets = pieces[ix]
    b = ctrl.reshape(-1, 4, 3)
    best = np.full(nbar, -np.inf)
    upper = np.full(nbar, -np.inf)
    arg = np.empty((nbar, 3))   # x,u,v
    segment = np.empty(nbar, dtype=int)
    evaluations = 0
    for depth in range(55):
        scores = sign * b[:, :, 0] + np.hypot(b[:, :, 1], b[:, :, 2])
        evaluations += len(b)
        for i, endpoint in ((0, 0), (-1, 1)):
            old = best.copy()
            np.maximum.at(best, ids, scores[:, i])
            update = (scores[:, i] == best[ids]) & (best[ids] > old[ids])
            j = np.full(nbar, len(b), dtype=int)
            np.minimum.at(j, ids[update], np.flatnonzero(update))
            mask = j < len(b)
            jj = j[mask]
            dy = b[jj, i, 1:]
            length = np.hypot(dy[:, 0], dy[:, 1])
            arg[mask, 0] = brackets[jj, endpoint]
            arg[mask, 1:] = sign * dy / np.where(length > 0, length, 1)[:, None]
            segment[mask] = ix[jj]
        ceiling = np.max(scores, axis=1)
        active = ceiling > best[ids] + tol
        np.maximum.at(upper, ids[~active], ceiling[~active])
        if not active.any():
            break
        b = halve(b[active])
        l, h = brackets[active].T
        m = l + (h-l) * 0.5
        brackets = np.concatenate((np.column_stack((l, m)), np.column_stack((m, h))))
        ids = np.tile(ids[active], 2)
        ix = np.tile(ix[active], 2)
    else:
        raise ArithmeticError('subdivision failed to meet tolerance after 55 levels')
    if not (np.all(best <= upper) and np.all(upper <= best + tol)):
        raise ArithmeticError('inconsistent envelope bracket')
    return dict(best=best, upper=upper, witness=arg, segment=segment, depth=depth, boxes=evaluations)


def load_pieces(data, free):
    """Split at *every* knot reached by *any* axle, including entry/exit tails."""
    from scipy.interpolate import BSpline
    spline = BSpline.basis_element([-2., -1., 0., 1., 2.], extrapolate=False)
    deck = np.asarray(data['deck'], dtype=int)
    h = float(data['h'])
    all_pieces, all_loads = [], []
    for train in data['trains']:
        axle = np.asarray(train, float)
        off = axle[:, 0]
        end = h * (len(deck)-1) + off.max()
        knots = off[:, None] + h * np.arange(-2, len(deck)+2)
        cuts = np.unique(np.clip(np.r_[knots.ravel(), 0., end], 0., end))
        pieces = np.column_stack((cuts[:-1], cuts[1:]))
        all_pieces.append(pieces)
        s = np.linspace(cuts[:-1], cuts[1:], 4, axis=1)
        z = (s[:, :, None, None] - off[None, None, :, None]) / h - np.arange(len(deck))
        w = np.nan_to_num(spline(z), nan=0.0)
        force = axle[:, 1:].reshape((-1, 3, 2))
        nd = np.zeros((len(s), 4, len(data['xy']), 2, 3))
        nd[:, :, deck] = np.einsum('psaj,adc->psjcd', w, force, optimize=True)
        all_loads.append(nd.reshape(len(s), 4, -1, 3)[:, :, free])
    return np.vstack(all_pieces), np.concatenate(all_loads)


def force_method(C, flex, thermal, outage):
    """Use equilibrium plus compatibility in the left null space of C.

    With N a basis of self-equilibrating axial forces, the displacement
    condition is N.T @ (flex*force + thermal) == 0. This bypasses the
    stiffness matrix completely. Solve unit load and thermal cases together.
    """
    from scipy.linalg import solve
    mask = np.arange(len(C)) != outage
    A = C[mask]
    ndof = A.shape[1]
    q = np.linalg.qr(A, mode='complete')[0]
    N = q[:, ndof:]
    scale = np.median(flex[mask])
    lhs = np.vstack((A.T, N.T * (flex[mask]/scale)))
    rhs = np.zeros((len(A), ndof+3))
    rhs[:ndof, :ndof] = np.eye(ndof)
    rhs[ndof:, ndof:] = -(N.T @ thermal[mask]) / scale
    unit = np.zeros((len(C), ndof+3))
    unit[mask] = solve(lhs, rhs)
    residual = float(np.max(np.abs(lhs @ unit[mask] - rhs)))
    return unit[:, :ndof], unit[:, ndof:], residual


def validate(input_dir, losses, ref=None, tol=2e-9):
    """Compare a supplied (outage, min/max, bar) force envelope in kN.
    
    With ref=None, include independently recovered 'envelope' in the return
    dictionary. Otherwise include maximum difference to the midpoint and
    maximum distance outside the numerical brackets.
    """
    import json
    from pathlib import Path
    data = json.loads((Path(input_dir)/'bridge.json').read_text())
    xy = np.asarray(data['xy'])
    bars = np.asarray(data['bars'], float)
    a, b = bars[:, :2].T.astype(int)
    ea = bars[:, 2].copy()
    for i, v in losses.items():
        ea[int(i)] *= (100.0-float(v))/100.0
    delta = xy[b]-xy[a]
    length = np.sqrt(np.sum(delta**2, axis=1))
    incidence = np.eye(len(xy))[b] - np.eye(len(xy))[a]
    free = np.delete(np.arange(2*len(xy)), data['fixed'])
    C = (incidence[:, :, None] * (delta / length[:, None])[:, None, :])
    C = C.reshape(len(bars), -1)[:, free]
    thermal = np.asarray(data['thermal'])
    pieces, loads = load_pieces(data, free)
    nodal = coefficients(loads)
    vals, widths = [], []
    max_err = 0.0
    boxes = depth = 0
    for outage in data['outages']:
        force, temp, residual = force_method(C, length/ea, thermal, outage)
        max_err = max(max_err, residual)
        ctrl = np.einsum('bd,pdic->pbic', force, nodal, optimize=True)
        ctrl += temp[None, :, None, :]
        for sign in (-1, 1):
            outcome = bound(pieces, ctrl, sign, tol)
            # The unloaded state is feasible even without any thermal forcing.
            lo = np.maximum(outcome['best'], 0.)
            hi = np.maximum(outcome['upper'], 0.)
            vals.append(sign * (hi+lo)/2)
            widths.append(hi-lo)
            boxes += outcome['boxes']
            depth = max(depth, outcome['depth'])
    shape = (len(data['outages']), 2, len(bars))
    result = np.array(vals).reshape(shape)
    width = np.array(widths).reshape(shape)
    report = dict(shape=list(shape), units='kN', pieces=int(len(pieces)),
                  boxes=boxes, max_depth=depth, max_bracket_width=float(width.max()),
                  max_scaled_system_residual=max_err)
    if ref is None:
        report['envelope'] = result.tolist()
    else:
        supplied = np.asarray(ref, dtype=float)
        if supplied.shape != shape or not np.isfinite(supplied).all():
            raise ValueError('invalid envelope supplied for independent check')
        gap = np.abs(supplied-result)
        report.update(max_abs_diff=float(gap.max()),
                      worst_index=list(map(int, np.unravel_index(gap.argmax(), shape))),
                      max_outside_bracket=float(np.maximum(gap-width/2, 0.).max()))
    return report
