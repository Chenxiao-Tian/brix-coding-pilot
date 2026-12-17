#!/usr/bin/env python3
"""Find two banks from the public masks by counting polynomial remainders."""
import json
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

BITS, CAP, COUNT = 217, 3906, 23436
WIDTH = (BITS + 3) // 4
DEGREE = COUNT // CAP  # Test the hypothesis of a regular bipartite graph.


def log(message):
    print(message, file=sys.stderr)


def rem(x, f):
    """Polynomial remainder over GF(2), with the constant term in bit 0."""
    size = f.bit_length()
    while (shift := x.bit_length() - size) >= 0:
        x ^= f << shift
    return x


def gcd(a, b):
    while b:
        a, b = b, rem(a, b)
    return a


def factors():
    # Squaring a root doubles its exponent. For roots of exact order BITS,
    # each Frobenius orbit therefore has size d = ord_BITS(2).
    d = 1
    while pow(2, d, BITS) != 1:
        d += 1
    smaller = [(1 << k) | 1 for k in range(1, BITS) if BITS % k == 0]
    # Exclude all smaller orders. Remaining irreducible factors have degree
    # d, so any surviving degree-d divisor is itself irreducible.
    for f in range((1 << d) | 1, 2 << d, 2):
        if rem((1 << BITS) | 1, f) == 0 and all(gcd(f, g) == 1 for g in smaller):
            yield f


def project(columns, f):
    # Tabulate the remainder of each shifted byte by linearity.
    result = [0] * COUNT
    basis = 1
    for column in columns:
        table = [0]
        for _ in range(8):
            table += [v ^ basis for v in table]
            basis = rem(basis << 1, f)
        result = [r ^ table[b] for r, b in zip(result, column)]
    return result


def collapse(values):
    freq = Counter(values)
    if not CAP <= len(freq) <= 2 * CAP or max(freq.values()) > DEGREE:
        return
    if len(freq) == CAP:
        yield values
        return
    # For any partial bucket a, its mate must have complementary weight.
    # This gives all possible shifts without a search over the ambient space.
    a = max((x for x in freq if freq[x] < DEGREE), key=freq.get)
    for b, weight in freq.items():
        if a == b or freq[a] + weight != DEGREE:
            continue
        shift = a ^ b
        if all(n + freq.get(x ^ shift, 0) == DEGREE for x, n in freq.items()):
            yield [min(x, x ^ shift) for x in values]


def endpoints(queries):
    columns = list(zip(*(q.to_bytes((BITS + 7) // 8, 'little') for q in queries)))
    singles = {}
    sizes = []
    for f in factors():
        r = project(columns, f)
        sizes.append(len(set(r)))
        # One extra binary choice per endpoint allows at most 2*CAP values.
        if sizes[-1] <= 2 * CAP:
            singles[f] = r
    log(f'Order-{BITS} factors: {len(sizes)}, single supports: {sorted(sizes)}')
    for f, g in combinations(singles, 2):
        d = g.bit_length() - 1
        pair = [(a << d) | b for a, b in zip(singles[f], singles[g])]
        for labels in collapse(pair):
            ids = {x: i for i, x in enumerate(sorted(set(labels)))}
            if len(ids) == CAP:
                log(f'Factors {f:#x}, {g:#x}: {len(set(pair))} buckets -> {CAP} labels')
                yield {f, g}, [ids[x] for x in labels]


def integrate(queries, left, right):
    # Keep the two vertex sets disjoint. An arbitrary zero in each connected
    # component fixes the freedom to translate both banks by the same mask.
    adj = [[] for _ in range(2 * CAP)]
    for q, i, j in zip(queries, left, right):
        adj[i].append((j + CAP, q))
        adj[j + CAP].append((i, q))
    masks = [None] * len(adj)
    for root in range(len(adj)):
        if masks[root] is not None:
            continue
        masks[root] = 0
        stack = [root]
        while stack:
            u = stack.pop()
            for v, q in adj[u]:
                value = masks[u] ^ q
                if masks[v] is None:
                    masks[v] = value
                    stack.append(v)
                elif masks[v] != value:
                    return None
    encoded = [f'{x:0{WIDTH}x}' for x in masks]
    return {'left': encoded[:CAP], 'right': encoded[CAP:]}


def solve(queries):
    for (a, left), (b, right) in combinations(endpoints(queries), 2):
        if a.isdisjoint(b):
            answer = integrate(queries, left, right)
            if answer is not None:
                return answer
    raise ValueError('no consistent disjoint pair of endpoint partitions')


def main(source, destination):
    if source.resolve() == destination.resolve():
        raise ValueError('input and output must be different files')
    raw = json.loads(source.read_text(encoding='utf-8'))
    if type(raw) is not list or len(raw) != COUNT:
        raise ValueError(f'expected an array of {COUNT} queries')
    if any(type(s) is not str or len(s) != WIDTH for s in raw):
        raise ValueError('wrong query format')
    queries = [int(s, 16) for s in raw]
    if len(set(queries)) != COUNT or not 0 < min(queries) <= max(queries) < 1 << BITS:
        raise ValueError('expected distinct nonzero masks of the public dimension')
    answer = solve(queries)
    destination.write_text(json.dumps(answer, indent=2) + '\n', encoding='utf-8')
    log(f'Checked {COUNT} edge equations, wrote {CAP} masks per bank.')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: python3 -I -B alternative.py queries.json answer.json')
    try:
        main(Path(sys.argv[1]), Path(sys.argv[2]))
    except (OSError, ValueError, RecursionError) as exc:
        sys.exit(f'alternative.py: {exc}')
