"""Deterministic offline tests for the independent Tessera 14 v7 audit and public checker.
Run with python3 selftest.py ./audit_bin ./check. No challenge files are used.
"""
import collections
import itertools
import json
import pathlib
import random
import subprocess
import sys
import tempfile

d = 14
q = 1 << d
r = q - 1
n = q*r//2
exe = str(pathlib.Path(sys.argv[1]).resolve())
checker = str(pathlib.Path(sys.argv[2]).resolve())


def mul_t(x, poly):
    return (x << 1) ^ (poly if x >> (d - 1) else 0)


def find_poly():
    # A full nonzero cycle makes every nonzero polynomial residue a unit.
    for p in range(q+1, 2*q, 2):
        x = 1
        for i in range(q-1):
            x = mul_t(x, p)
            if x == 1:
                if i == q-2:
                    return p
                break
    raise ValueError('no full cycle')


poly = find_poly()
rows = []
for x in range(q):
    v = []
    for _ in range(d):
        v.append(x)
        x = mul_t(x, poly)
    rows.append(v)


def apply(m, a):
    z = 0
    for j, t in enumerate(m):
        if a >> j & 1:
            z ^= t
    return z


def encode(matrix):
    return ''.join(' '.join(f'{v:04x}' for v in m)+'\n' for m in matrix).encode()


rng = random.Random(2198)


def fixture(i):
    # Bit 13 is deliberately unused by every input plane. Cover all 6 x 6
    # basis choices on the first 36 planes, then vary the subspaces as well.
    if i <= 36:
        choices = list(itertools.permutations([1, 2, 3], 2))
        x, y = choices[(i-1)//6]
        # Include the statement's identity example P(1,2) = P(3,1).
        u, v = choices[(i-1+4) % 6]
        return [x, y, apply(rows[i], u), apply(rows[i], v)]
    x, y = rng.sample(range(1, q//2), 2)
    u, v = rng.sample([x, y, x ^ y], 2)
    return [x, y, apply(rows[i], u), apply(rows[i], v)]


with tempfile.TemporaryDirectory() as tmp:
    planes = pathlib.Path(tmp, 'planes.txt')
    answer = pathlib.Path(tmp, 'answer.txt')
    fixtures = [fixture(i) for i in range(1, q)]
    planes.write_bytes(encode(fixtures))
    totals = collections.Counter()

    def run(name, blob, rc, directions=None):
        answer.write_bytes(blob)
        result = subprocess.run([exe, str(planes), str(answer)], capture_output=True)
        assert result.returncode == rc, (name, result)
        obj = json.loads(result.stdout)
        record = {'case': name, 'audit': obj}
        if rc != 2:
            chk = subprocess.run([checker, str(planes), str(answer)], capture_output=True)
            public = json.loads(chk.stdout)
            record['public'] = public
            assert chk.returncode == rc and public['score'] == int(rc == 0), record
            assert ('error' in public) == (obj['status'] == 'invalid'), record
            if 'error' not in public:
                assert public['planes_matched'] == obj['planes_matched'], record
                assert (public['permutation_directions'] == r) == (obj['full_rank_pairs'] == n), record
            if directions is not None:
                assert public['permutation_directions'] == directions, record
        totals[obj['status']] += 1
        print(json.dumps(record, sort_keys=True), flush=True)
        return obj

    raw = encode(rows[1:])
    ok = run('all basis choices', raw, 0, r)
    assert ok == dict(status='pass', full_rank_pairs=n, pairs_total=n,
                      planes_matched=r, planes_total=r, first_bad_plane=None,
                      first_bad_pair=None)

    # Whitespace and width constraints, including exactly 2 MiB.
    padded = raw[:-1].replace(b' ', b'\v').replace(b'\n', b'\r\n')
    assert run('exactly 2 MiB', padded.ljust(2**21, b'\f'), 0, r) == ok
    for name, bad in [
        ('oversized', raw.ljust(2**21+1, b' ')), ('empty', b''),
        ('missing word', raw[:-5]), ('extra word', raw+b'0000'),
        ('uppercase', raw.upper()), ('out of range', b'4000'+raw[4:]),
        ('NUL', b'\0'+raw), ('non-ASCII', raw+b'\x80'),
        ('short word', raw[1:]), ('long word', b'0'+raw),
        ('included zero map', encode(rows))]:
        assert run(name, bad, 1)['status'] == 'invalid'

    # This adds a bit outside the original input subspace. An isomorphism
    # sends the changed subspace to a different plane. The unchanged output
    # is wrong at exactly one message; every map difference remains invertible.
    t = fixtures[-1]
    t[0] ^= q//2
    planes.write_bytes(encode(fixtures))
    broken = run('one changed input plane', raw, 1, r)
    assert broken['full_rank_pairs'] == n and broken['first_bad_plane'] == r
    assert broken['planes_matched'] == r-1 and broken['first_bad_pair'] is None
    t[0] ^= q//2
    planes.write_bytes(encode(fixtures))

    # A degenerate image cannot satisfy a plane even if both columns
    # individually belong to the target.
    dup = rows[1:]
    dup[0] = [1, 1] + dup[0][2:]
    collision = run('collapsed image', encode(dup), 1)
    assert collision['planes_matched'] == r-1 and collision['first_bad_plane'] == 1
    assert collision['first_bad_pair'] == [0, 1]

    # One duplicate across the boundary of two bit-sliced batches.
    dup = rows[1:]
    dup[63] = dup[62]
    one = run('one singular pair', encode(dup), 1, 0)
    assert one['full_rank_pairs'] == n-1 and one['first_bad_pair'] == [63, 64]

    # Grouped duplicates give an exact count, including nonadjacent singular pairs.
    ids = [(i*i + 47*i) % 143 for i in range(q)]
    bad = sum(c*(c-1)//2 for c in collections.Counter(ids).values())
    grouped = run('repeated maps', encode([rows[i] for i in ids[1:]]), 1, 0)
    assert grouped['full_rank_pairs'] == n-bad

    # Compare an unrelated family against scalar elimination on distinct pairs.
    pool = [[0]*d] + [[rng.randrange(q) for _ in range(d)] for _ in range(129)]
    ids = [0] + [rng.randrange(len(pool)) for _ in range(r)]
    counts = collections.Counter(ids)

    def independent(left, right):
        basis = [0]*d
        for x, y in zip(left, right):
            bitvec = x ^ y
            while bitvec:
                j = bitvec.bit_length()-1
                if not basis[j]:
                    basis[j] = bitvec
                    break
                bitvec ^= basis[j]
            else:
                return False
        return True

    exact = sum(counts[i]*counts[j] for i, x in enumerate(pool)
                for j, y in enumerate(pool[:i]) if independent(x, y))
    sample = run('scalar rank comparison', encode([pool[i] for i in ids[1:]]), 1, 0)
    assert sample['full_rank_pairs'] == exact

    # All input planes avoid the top bit. Precomposing every field
    # multiplication with the same projection preserves all plane matches.
    # Its sole nonzero kernel element is the top bit, so exactly one
    # direction fails, yet every pair of maps has a singular difference.
    trunc = run('one bad direction', encode([m[:-1]+[0] for m in rows[1:]]), 1, r-1)
    assert trunc['full_rank_pairs'] == 0 and trunc['planes_matched'] == r
    assert trunc['first_bad_plane'] is None and trunc['first_bad_pair'] == [0, 1]

    # These malformed fixtures exercise only the audit's input validation.
    t[0] = 0
    planes.write_bytes(encode(fixtures))
    assert run('zero input vector', raw, 2)['status'] == 'setup_error'
    t[0] = q//2
    t[2] = t[3]
    planes.write_bytes(encode(fixtures))
    assert run('repeated output vector', raw, 2)['status'] == 'setup_error'
print(json.dumps({'result': 'PASS', 'cases': sum(totals.values()),
                  'checked_by_both': sum(totals.values())-totals['setup_error'],
                  'counts': dict(totals)}, sort_keys=True))
