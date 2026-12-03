"""Published resource cases and independent closed-form expected answers."""
import argparse
import bisect
import json
import random
import sys
from weave import Engine


LIMITS = {
    'history': {'update_cpu_seconds': 30, 'peak_rss_mib': 768, 'wall_seconds': 120},
    'interleaved': {'update_cpu_seconds': 30, 'peak_rss_mib': 768, 'wall_seconds': 120},
    'nested': {'update_cpu_seconds': 30, 'peak_rss_mib': 768, 'wall_seconds': 120},
}


def ins(ident, anchor, pattern, repeat):
    return {'op': 'insert', 'id': ident, 'anchor': anchor, 'pattern': pattern, 'repeat': repeat}


def hide(ident, ranges):
    return {'op': 'hide', 'id': ident, 'ranges': ranges}


def toggle(ident, enabled):
    return {'op': 'set', 'id': ident, 'enabled': enabled}


def check(actual, expected):
    def exact(a, b):
        if type(a) is not type(b):
            return False
        if isinstance(b, (tuple, list)):
            return len(a) == len(b) and all(exact(x, y) for x, y in zip(a, b))
        return a == b
    if not exact(actual, expected):
        raise AssertionError((actual, expected))


class Fenwick:
    def __init__(self, n):
        self.tree = [0] * (n + 1)

    def add(self, pos):
        pos += 1
        while pos < len(self.tree):
            self.tree[pos] += 1
            pos += pos & -pos

    def kth(self, k):
        pos = 0
        bit = 1 << (len(self.tree).bit_length() - 1)
        while bit:
            nxt = pos + bit
            if nxt < len(self.tree) and self.tree[nxt] <= k:
                k -= self.tree[nxt]
                pos = nxt
            bit >>= 1
        return pos


def history(small):
    count, n = (80, 1000) if small else (16000, 10**12)
    center = n // 2
    rng = random.Random(63389)
    order = list(range(count))
    rng.shuffle(order)
    tree = Fenwick(count)
    patterns = ('xy', '😀界', 'a\u0301')
    plan = []
    for i, ident in enumerate(order):
        tree.add(ident)
        k = i // 3
        chosen = tree.kth(k)
        plan.append((ident, k, chosen, patterns[chosen % 3]))
    e = Engine()
    initial = e.commit(0, [ins('base', None, 'abcd', n // 4)])
    left = e.cursor(initial, center + 1, 'left')
    right = e.cursor(initial, center + 1, 'right')
    revisions = []
    def updates():
        revision = initial
        for i, (ident, k, chosen, pattern) in enumerate(plan):
            revision = e.commit(revision, [ins(f'r{ident:05d}', ('base', center), patterns[ident % 3], 4)])
            revisions.append(revision)
            check(e.length(revision), n + 8 * (i + 1))
            pos = center + 1 + 8 * k
            check(e.select(revision, pos + 5), (f'r{chosen:05d}', 5, pattern[1]))
            check(e.slice(revision, pos, pos + 8), pattern * 4)
            check(e.resolve(revision, left), center + 1)
            check(e.resolve(revision, right), center + 1 + 8 * (i + 1))
            old = i // 2
            _, oldk, oldchosen, oldpattern = plan[old]
            check(e.select(revisions[old], center + 1 + oldk * 8 + 5), (f'r{oldchosen:05d}', 5, oldpattern[1]))
    def verify():
        check(e.length(initial), n)
        check(e.slice(initial, 0, 64), 'abcd' * 16)
        final = revisions[-1]
        for ident in range(count):
            check(e.rank(final, (f'r{ident:05d}', 0)), center + 1 + 8 * ident)
        for i, revision in enumerate(revisions):
            check(e.length(revision), n + 8 * (i + 1))
        return {'revisions_checked': len(revisions), 'run_boundaries_checked': count}
    return e, updates, verify, {'logical_initial_symbols': n, 'updates': count, 'retained_revisions': count + 1}


def union(ranges):
    result = []
    for a, b in sorted(ranges):
        if result and a <= result[-1][1]:
            result[-1] = (result[-1][0], max(b, result[-1][1]))
        else:
            result.append((a, b))
    return result


def visible_before(ranges, pos):
    return pos - sum(max(0, min(pos, b) - a) for a, b in ranges if a < pos)


def interleaved(small):
    n, count, child_length, steps = (1000, 12, 10, 80) if small else (10**12, 2048, 10**6, 2400)
    offsets = [(i + 1) * n // (count + 1) for i in range(count)]
    ranges = [(n * (i % 16) // 32, n * (16 + (i * 7) % 16) // 32) for i in range(64)]
    active = [False] * 64
    rng = random.Random(72409)
    plan = []
    for step in range(steps):
        which = rng.randrange(64)
        enabled = bool(rng.randrange(2))
        active[which] = enabled
        merged = union([ranges[i] for i in range(64) if active[i]])
        own = visible_before(merged, n)
        j = step % count
        a = offsets[j]
        start = visible_before(merged, a) + int(not any(lo <= a < hi for lo, hi in merged)) + j * child_length
        p = offsets[0] + 1
        cursor_left = visible_before(merged, p)
        plan.append((which, enabled, own + count * child_length, j, start, cursor_left, tuple(merged)))
    e = Engine()
    original = e.commit(0, [ins('base', None, 'abcd', n // 4)])
    left = e.cursor(original, offsets[0] + 1, 'left')
    right = e.cursor(original, offsets[0] + 1, 'right')
    edits = [ins(f'c{i:04d}', ('base', offset), 'UV', child_length // 2) for i, offset in enumerate(offsets)]
    for i, (a, b) in enumerate(ranges):
        edits.extend([hide(f'h{i}', [('base', a, b)]), toggle(f'h{i}', False)])
    initial = e.commit(original, edits)
    revisions = []
    def updates():
        revision = initial
        for which, enabled, length, j, start, cur, merged in plan:
            revision = e.commit(revision, [toggle(f'h{which}', enabled)])
            revisions.append(revision)
            check(e.length(revision), length)
            offset = min(7, child_length - 1)
            check(e.select(revision, start + offset), (f'c{j:04d}', offset, 'UV'[offset % 2]))
            width = min(8, child_length)
            check(e.slice(revision, start, start + width), ('UV' * 4)[:width])
            check(e.resolve(revision, left), cur)
            check(e.resolve(revision, right), cur + child_length)
    def verify():
        check(e.length(initial), n + count * child_length)
        check(e.length(original), n)
        merged = plan[-1][-1]
        final = revisions[-1]
        for j, a in enumerate(offsets):
            start = visible_before(merged, a) + int(not any(lo <= a < hi for lo, hi in merged)) + j * child_length
            check(e.rank(final, (f'c{j:04d}', 0)), start)
            check(e.select(final, start + child_length - 1), (f'c{j:04d}', child_length - 1, 'V'))
        for i, revision in enumerate(revisions):
            check(e.length(revision), plan[i][2])
        return {'revisions_checked': len(revisions), 'run_boundaries_checked': count * 2}
    return e, updates, verify, {'logical_initial_symbols': n + count * child_length, 'updates': steps, 'retained_revisions': steps + 2}


def nested(small):
    depth, n, steps = (8, 30, 80) if small else (32, 10**9, 1200)
    patterns = ('aB', '😀界', '12')
    offsets = [None] + [n // 3 + i for i in range(1, depth)]
    active = [False] * (2 * depth)
    rng = random.Random(81679)
    plan = []
    def segments(visible, level=0):
        ident, pattern = f'n{level:02d}', patterns[level % 3]
        if level + 1 == depth:
            return [(ident, 0, n, pattern)] if visible[level] else []
        cut = offsets[level + 1] + 1
        result = [(ident, 0, cut, pattern)] if visible[level] else []
        result += segments(visible, level + 1)
        if visible[level]:
            result.append((ident, cut, n - cut, pattern))
        return result
    for step in range(steps):
        which = rng.randrange(2 * depth)
        enabled = bool(rng.randrange(2))
        active[which] = enabled
        visible = [not (active[2 * i] or active[2 * i + 1]) for i in range(depth)]
        pieces = segments(visible)
        length = sum(piece[2] for piece in pieces)
        rank = rng.randrange(length) if length else None
        chosen = None
        if rank is not None:
            remain = rank
            for ident, start, size, pattern in pieces:
                if remain < size:
                    chosen = (ident, start + remain, pattern[(start + remain) % 2])
                    break
                remain -= size
        target = step % depth
        pos = min(7, n - 1)
        target_rank = sum((offsets[i + 1] + 1) for i in range(target) if visible[i]) + (pos if visible[target] else 0)
        plan.append((which, enabled, length, rank, chosen, target, target_rank))
    e = Engine()
    edits = []
    for i in range(depth):
        anchor = None if i == 0 else (f'n{i - 1:02d}', offsets[i])
        edits.append(ins(f'n{i:02d}', anchor, patterns[i % 3], n // 2))
        for j in range(2):
            ident = f'h{2 * i + j}'
            edits.extend([hide(ident, [(f'n{i:02d}', 0, n), (f'n{i:02d}', n // 3, 2 * n // 3)]), toggle(ident, False)])
    initial = e.commit(0, edits)
    revisions = []
    def updates():
        revision = initial
        for i, (which, enabled, length, rank, chosen, target, target_rank) in enumerate(plan):
            revision = e.commit(revision, [toggle(f'h{which}', enabled)])
            revisions.append(revision)
            check(e.length(revision), length)
            check(e.rank(revision, (f'n{target:02d}', min(7, n - 1))), target_rank)
            if rank is not None:
                check(e.select(revision, rank), chosen)
                check(e.slice(revision, rank, rank + 1), chosen[2])
            old = i // 2
            check(e.length(revisions[old]), plan[old][2])
    def verify():
        check(e.length(initial), n * depth)
        for i, revision in enumerate(revisions):
            check(e.length(revision), plan[i][2])
            if plan[i][3] is not None:
                check(e.select(revision, plan[i][3]), plan[i][4])
        return {'revisions_checked': len(revisions), 'maximum_nesting': depth}
    return e, updates, verify, {'logical_initial_symbols': n * depth, 'updates': steps, 'retained_revisions': steps + 1}


def boundary(payload, serve):
    print(json.dumps(payload), flush=True)
    if serve and not sys.stdin.readline():
        raise RuntimeError('controller disconnected')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', choices=tuple(LIMITS), required=True)
    parser.add_argument('--small', action='store_true')
    parser.add_argument('--serve', action='store_true')
    args = parser.parse_args()
    e, updates, verify, description = globals()[args.case](args.small)
    boundary({'phase': 'initialized', 'case': args.case, 'description': description}, args.serve)
    updates()
    boundary({'phase': 'updated', 'case': args.case}, args.serve)
    result = verify()
    boundary({'phase': 'verified', 'case': args.case, 'verification': result}, args.serve)


if __name__ == '__main__':
    main()
