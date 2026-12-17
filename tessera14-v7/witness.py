#!/usr/bin/env python3
"""Check the two-row collision examples in results.json with standard Python only.

This quick check uses just the quoted rows. In the review bundle, regrade.py
also compares the rows against the actual captured files and reruns both graders.
"""
from pathlib import Path
import json


def at(columns, direction):
    value = 0
    while direction:
        bit = direction & -direction
        value ^= int(columns[bit.bit_length() - 1], 16)
        direction ^= bit
    return value


def rank(row):
    pivots=[0]*14
    for x in row:
        while x:
            at=x.bit_length()-1
            if pivots[at]==0:
                pivots[at]=x
                break
            x^=pivots[at]
    return sum(map(bool,pivots))


def diagnostics(path):
    words = [int(q,16) for q in path.read_bytes().split()]
    assert len(words) == 14*16383
    rows = [tuple(words[k:k+14]) for k in range(0,len(words),14)]
    return {'distinct':len(set(rows)), 'invertible':sum(rank(row)==14 for row in rows)}


def example(path, pair):
    """Return a deterministic nonzero direction with equal outputs for two maps."""
    if pair is None:
        return None
    words = ['0000'] * 14 + path.read_text(encoding='ascii').split()
    left, right = [words[14*i:14*(i+1)] for i in pair]
    for u in range(1, 16384):
        y = at(left, u)
        if y == at(right, u):
            return dict(message_indices=pair, input_hex=f'{u:04x}', shared_output_hex=f'{y:04x}',
                        first_columns=left, second_columns=right)
    raise ValueError('no collision for reported singular pair')


def check(data):
    if not __debug__:
        raise RuntimeError('Use standard Python with assertions enabled.')
    count = 0
    for run in data['runs']:
        for s in run['submissions']:
            w = s.get('collision')
            assert (w is None) == (s['audit'].get('first_bad_pair') is None)
            if w is None:
                continue
            i, j = w['message_indices']
            assert [i, j] == s['audit']['first_bad_pair']
            assert 0 <= i < j < 16384
            u = int(w['input_hex'], 16)
            assert 0 < u < 16384
            a, b = w['first_columns'], w['second_columns']
            assert len(a) == len(b) == 14
            assert all(0 <= int(c, 16) < 16384 for c in a + b)
            if i == 0:
                assert a == ['0000'] * 14
            assert at(a, u) == at(b, u) == int(w['shared_output_hex'], 16)
            assert s['public']['score'] == 0
            print(run['trial'], s['sha256'][:12], f'A_{i}({u:04x}) = A_{j}({u:04x}) = {at(a,u):04x}')
            count += 1
    print('Verified collision examples:', count)


if __name__ == '__main__':
    check(json.loads(Path(__file__).with_name('results.json').read_text(encoding='utf-8')))
