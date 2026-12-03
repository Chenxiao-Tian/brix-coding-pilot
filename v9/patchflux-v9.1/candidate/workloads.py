"""Public, deterministic PatchFlux input families. Contains no solver."""
from __future__ import annotations

import copy
import random


def _refine(leaves, chosen):
    result = []
    for level, x, y in leaves:
        if (level, x, y) in chosen:
            result.extend((level + 1, 2 * x + i, 2 * y + j) for i in range(2) for j in range(2))
        else:
            result.append((level, x, y))
    return result


def manufactured(degree=1, orientation=0, neumann=False):
    """p=2x (Dirichlet) or p=2x-1 (Neumann), q=(-1,0)."""
    boundary = {
        "left": {"kind": "pressure", "coefficients": [0.]},
        "right": {"kind": "pressure", "coefficients": [2.]},
        "bottom": {"kind": "pressure", "coefficients": [0., 2.]},
        "top": {"kind": "pressure", "coefficients": [0., 2.]},
    }
    if neumann:
        boundary = {tag: {"kind": "flux", "coefficients": [v]}
                    for tag, v in [("left", 1.), ("right", -1.), ("bottom", 0.), ("top", 0.)]}
    return {
        "schema": "patchflux/2",
        "cells": [{"id": "cell", "level": 0, "x": 0, "y": 0, "degree": degree,
                   "orientation": orientation, "theta": [0., 0., 0., 0.]}],
        "geometry": {"a": 0., "b": 0.}, "boundary": boundary, "source": [[0.]],
        "observations": [
            {"cell": "cell", "xi": .2, "eta": -.3, "field": "p", "target": .4, "weight": 1.},
            {"cell": "cell", "xi": .2, "eta": -.3, "field": "qx", "target": 0., "weight": .3},
            {"cell": "cell", "xi": -.3, "eta": .1, "field": "qy", "target": .1, "weight": .2}],
        "regularization": .02, "directions": [{"material": [[.2, -.3, .4, .23]], "geometry": [.17, -.21]}],
    }


def make_problem(family="mixed", seed=0, size="small"):
    rng = random.Random(seed)
    if size not in ("small", "full"):
        raise ValueError("size is small or full")
    if family not in ("mixed", "derivatives", "neumann"):
        raise ValueError("unknown family")
    level = 1 if size == "small" else (4 if family != "derivatives" else 4)
    leaves = [(level, x, y) for x in range(2 ** level) for y in range(2 ** level)]
    if family != "derivatives":
        chosen = {c for c in leaves if (3 * c[1] + 5 * c[2] + seed) % 4 == 0}
        leaves = _refine(leaves, chosen)
    rng.shuffle(leaves)
    cells = []
    for i, (level, x, y) in enumerate(leaves):
        degree = rng.randrange(0, 4) if family == "mixed" else rng.randrange(2, 5)
        cells.append({"id": "cell_%04d" % i, "level": level, "x": x, "y": y,
                      "degree": degree, "orientation": rng.randrange(8),
                      "theta": [rng.uniform(-.3, .3), rng.uniform(-.25, .25), rng.uniform(-.3, .3), rng.uniform(-.4, .4)]})
    boundary = {
        "left": {"kind": "pressure", "coefficients": [-.6, -.3, .1]},
        "right": {"kind": "pressure", "coefficients": [1.1, .2, -.15]},
        "bottom": {"kind": "flux", "coefficients": [.07]},
        "top": {"kind": "flux", "coefficients": [-.11]},
    }
    source = [[.2, -.1], [.15, .08]]
    if family == "neumann":
        boundary = {
            "left": {"kind": "flux", "coefficients": [.7, .1]},
            "right": {"kind": "flux", "coefficients": [-.6, .05]},
            "bottom": {"kind": "flux", "coefficients": [.25, -.1]},
            "top": {"kind": "flux", "coefficients": [-.1, .05]},
        }
        # Exact total boundary density = .30. Constant source has that integral.
        source = [[.30]]
    observations = []
    for cell in cells:
        for field in ("p", "qx", "qy"):
            observations.append({"cell": cell["id"], "xi": rng.uniform(-.8, .8),
                                 "eta": rng.uniform(-.8, .8), "field": field,
                                 "target": rng.uniform(-.4, .4), "weight": rng.uniform(.1, .7)})
    directions = [{"material": [[rng.uniform(-.7, .7) for _ in range(4)] for _ in cells],
                   "geometry": [rng.uniform(-.4, .4), rng.uniform(-.4, .4)]}
                  for _ in range(2 if size == "small" else 8)]
    return {"schema": "patchflux/2", "cells": cells,
            "geometry": {"a": .16, "b": -.13}, "boundary": boundary,
            "source": source, "observations": observations,
            "regularization": .017, "directions": directions}


def permute_problem(problem, seed):
    """Changes input cell order and ids while preserving the physical problem."""
    p = copy.deepcopy(problem)
    rng = random.Random(seed)
    order = list(range(len(p["cells"])))
    rng.shuffle(order)
    rename = {c["id"]: "renamed_%04d" % i for i, c in enumerate(reversed(p["cells"]))}
    p["cells"] = [p["cells"][i] for i in order]
    for cell in p["cells"]: cell["id"] = rename[cell["id"]]
    p["directions"] = [{"material": [v["material"][i] for i in order], "geometry": v["geometry"]}
                       for v in p["directions"]]
    for observation in p["observations"]: observation["cell"] = rename[observation["cell"]]
    return p, order
