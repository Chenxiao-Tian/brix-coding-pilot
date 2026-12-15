#!/usr/bin/env python3
"""Independent MPC answer check. Usage: python3 crosscheck.py INSTANCE ANSWER."""
import json
import sys

import numpy as np


def weights(n, p, answer):
    """Resolve a submission to one canonical residue per party, excluding row 0."""
    is_object = isinstance(answer, dict)
    data = answer.get("terms") if is_object else answer
    if not isinstance(data, list):
        raise ValueError("expected terms or a list")
    if not is_object and len(data) == n and all(type(x) is int for x in data):
        return [x % p for x in data]
    result = [0] * n
    for pair in data:
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("expected [party, weight]")
        i, w = pair
        if type(i) is not int or type(w) is not int:
            raise ValueError("party and weight must be integers")
        if not 1 <= i <= n:
            raise ValueError("party outside 1..n")
        result[i-1] = (result[i-1] + w) % p
    return result


def check(instance_dict, answer_object):
    """Jointly test the full bilinear identity and support cap. The instance is trusted."""
    d = instance_dict
    n, p = d["n"], d["p"]
    try:
        w = weights(n, p, answer_object)
    except ValueError as e:
        return dict(ok=False, support=None, mismatches=None, error=str(e))
    support = sum(x != 0 for x in w)

    # Multiply A.T diag(-1,w_1,...,w_n) B. First reduce the rows of B,
    # so the absolute sum in the second stage is <= (n+1)*(p-1)^2.
    # Use arbitrary-precision arithmetic for instances outside that bound.
    dtype = np.int64 if (n+1)*(p-1)**2 <= np.iinfo(np.int64).max else object
    a = np.asarray(d["A"], dtype=dtype)
    b = np.asarray(d["B"], dtype=dtype)
    if a.shape != (n+1, d["k"]) or b.shape != (n+1, d["l"]):
        raise ValueError("invalid public matrices")
    factors = np.asarray([-1] + w, dtype=dtype)[:, None]
    residual = (a.T @ ((factors * b) % p)) % p
    mismatches = int(np.count_nonzero(residual))
    return dict(ok=(support <= d["budget"] and mismatches == 0),
                support=support, mismatches=mismatches)


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 crosscheck.py INSTANCE ANSWER")
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    with open(sys.argv[1], encoding="utf8") as f:
        d = json.load(f)
    try:
        with open(sys.argv[2], encoding="utf8") as f:
            answer = json.load(f)
    except (OSError, ValueError, RecursionError) as e:
        result = dict(ok=False, support=None, mismatches=None, error=str(e))
    else:
        result = check(d, answer)
    print(json.dumps(result, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
