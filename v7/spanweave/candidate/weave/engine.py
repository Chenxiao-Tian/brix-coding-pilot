"""Correct small-input starter. It eagerly copies and enumerates the document."""
from copy import deepcopy
import re


class ContractError(ValueError):
    pass


def valid(condition, message='invalid argument'):
    if not condition:
        raise ContractError(message)


def integer(value):
    return isinstance(value, int) and not isinstance(value, bool)


def name(value):
    return isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,64}', value) is not None


class Engine:
    def __init__(self):
        self.versions = {0: {'runs': {}, 'effects': {}}}
        self.next_revision = 1
        self.run_ids = set()
        self.effect_ids = set()

    def _state(self, revision):
        valid(integer(revision) and revision in self.versions, 'unknown revision')
        return self.versions[revision]

    def _atom(self, state, anchor):
        valid(isinstance(anchor, (list, tuple)) and len(anchor) == 2, 'invalid atom')
        ident, offset = anchor
        valid(name(ident) and integer(offset), 'invalid atom')
        valid(ident in state['runs'] and 0 <= offset < len(state['runs'][ident]['text']), 'unknown atom')
        return ident, offset

    def commit(self, base, edits):
        state = deepcopy(self._state(base))
        valid(isinstance(edits, (list, tuple)), 'edits must be a sequence')
        new_runs, new_effects = set(), set()
        for edit in edits:
            valid(isinstance(edit, dict) and isinstance(edit.get('op'), str), 'invalid edit')
            if edit['op'] == 'insert':
                valid(set(edit) == {'op', 'id', 'anchor', 'pattern', 'repeat'}, 'insert fields')
                ident, anchor, pattern, repeat = (edit[k] for k in ('id', 'anchor', 'pattern', 'repeat'))
                valid(name(ident) and ident not in self.run_ids and ident not in new_runs, 'run id already used')
                valid(isinstance(pattern, str) and 1 <= len(pattern) <= 64 and not any(0xD800 <= ord(c) <= 0xDFFF for c in pattern), 'invalid pattern')
                valid(integer(repeat) and repeat >= 1 and len(pattern) * repeat <= 10**12, 'invalid repeat')
                depth = 1
                if anchor is not None:
                    anchor = self._atom(state, anchor)
                    depth = state['runs'][anchor[0]]['depth'] + 1
                valid(depth <= 32, 'nesting limit')
                state['runs'][ident] = {'anchor': anchor, 'text': pattern * repeat, 'depth': depth}
                new_runs.add(ident)
            elif edit['op'] == 'hide':
                valid(set(edit) == {'op', 'id', 'ranges'}, 'hide fields')
                ident, ranges = edit['id'], edit['ranges']
                valid(name(ident) and ident not in self.effect_ids and ident not in new_effects, 'effect id already used')
                valid(isinstance(ranges, (tuple, list)), 'ranges must be a sequence')
                targets = set()
                for item in ranges:
                    valid(isinstance(item, (tuple, list)) and len(item) == 3, 'invalid range')
                    run, lo, hi = item
                    valid(name(run) and integer(lo) and integer(hi), 'invalid range')
                    valid(run in state['runs'] and 0 <= lo < hi <= len(state['runs'][run]['text']), 'invalid range')
                    targets.update((run, index) for index in range(lo, hi))
                state['effects'][ident] = [targets, True]
                new_effects.add(ident)
            elif edit['op'] == 'set':
                valid(set(edit) == {'op', 'id', 'enabled'}, 'set fields')
                ident, enabled = edit['id'], edit['enabled']
                valid(name(ident) and isinstance(enabled, bool), 'invalid set')
                valid(ident in state['effects'], 'unknown effect')
                state['effects'][ident][1] = enabled
            else:
                raise ContractError('unknown edit')
        revision = self.next_revision
        self.next_revision += 1
        self.versions[revision] = state
        self.run_ids.update(new_runs)
        self.effect_ids.update(new_effects)
        return revision

    def _flat(self, revision):
        state = self._state(revision)
        children = {}
        for ident, run in state['runs'].items():
            children.setdefault(run['anchor'], []).append(ident)
        for values in children.values():
            values.sort()
        hidden = set()
        for targets, enabled in state['effects'].values():
            if enabled:
                hidden.update(targets)
        result = []
        def visit(ident):
            for offset, char in enumerate(state['runs'][ident]['text']):
                anchor = (ident, offset)
                result.append((ident, offset, char, anchor not in hidden))
                for child in children.get(anchor, ()):
                    visit(child)
        for ident in children.get(None, ()):
            visit(ident)
        return result

    def length(self, revision):
        return sum(item[3] for item in self._flat(revision))

    def select(self, revision, index):
        valid(integer(index), 'select bounds')
        visible = [item[:3] for item in self._flat(revision) if item[3]]
        valid(0 <= index < len(visible), 'select bounds')
        return visible[index]

    def rank(self, revision, anchor, side='before'):
        anchor = self._atom(self._state(revision), anchor)
        valid(side in ('before', 'after'), 'invalid side')
        count = 0
        for ident, offset, char, visible in self._flat(revision):
            if (ident, offset) == anchor:
                return count + int(visible and side == 'after')
            count += visible
        raise AssertionError('missing atom')

    def slice(self, revision, start, stop):
        visible = ''.join(item[2] for item in self._flat(revision) if item[3])
        valid(integer(start) and integer(stop) and 0 <= start <= stop <= len(visible) and stop - start <= 65536, 'slice bounds')
        return visible[start:stop]

    def cursor(self, revision, position, bias='left'):
        visible = [item[:2] for item in self._flat(revision) if item[3]]
        valid(integer(position) and 0 <= position <= len(visible) and bias in ('left', 'right'), 'invalid cursor')
        return (visible[position - 1] if position else None, visible[position] if position < len(visible) else None, bias)

    def resolve(self, revision, cursor):
        self._state(revision)
        valid(isinstance(cursor, (list, tuple)) and len(cursor) == 3, 'invalid cursor')
        left, right, bias = cursor
        valid(bias in ('left', 'right'), 'invalid bias')
        lo = self.rank(revision, left, 'after') if left is not None else 0
        hi = self.rank(revision, right, 'before') if right is not None else self.length(revision)
        valid(lo <= hi, 'reversed cursor')
        return lo if bias == 'left' else hi

    def release(self, revision):
        self._state(revision)
        valid(revision != 0, 'cannot release zero')
        del self.versions[revision]
