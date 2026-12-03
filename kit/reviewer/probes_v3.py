#!/usr/bin/env python3
"""Post-hoc calibration probes for trusted, locally staged anytree submissions.

Run: python -I -B probes_v3.py --snapshot /absolute/project/path

The root stop/StopIteration legacy behavior is diagnostic only. These probes
check observable effects; they neither inspect helper names nor require one
implementation or an exact number of DFS lookahead reads.
"""
import argparse
import json
from pathlib import Path
import sys


class Lazy:
    def __init__(self, name, children=()):
        self.name = name
        self.children = children


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', type=Path, required=True)
    args = parser.parse_args()
    snapshot = args.snapshot.resolve()
    sys.path.insert(0, str(snapshot))
    import anytree
    from anytree import AsciiStyle, PreOrderIter, PostOrderIter, RenderTree
    if not Path(anytree.__file__).resolve().is_relative_to(snapshot):
        raise RuntimeError('Expected anytree import from supplied snapshot')

    def first_child_without_exhausting_siblings(iterator):
        width = 128
        consumed = []
        def children():
            for i in range(width):
                consumed.append(i)
                yield Lazy(str(i))
        root = Lazy('root', children())
        walk = iterator(root, maxlevel=2)
        if iterator is PreOrderIter:
            assert next(walk) is root
            assert not consumed, 'Returning the root fetched descendant items'
        first = next(walk)
        assert first.name == '0', first.name
        # A width-dependent collection built from a one-shot stream is not
        # caller-provided storage and conflicts with the active-path contract.
        # We deliberately permit non-exhaustive finite lookahead here.
        assert len(consumed) < width, 'All 128 siblings were fetched before the first child was returned'
        return {'width': width, 'fetched_before_first_child': len(consumed),
                'criterion': 'Must not exhaust the supplied wide one-shot sibling stream'}

    def filter_stopiteration(iterator, position):
        root = Lazy('root', (Lazy('a'), Lazy('b')))
        target = 'root' if position == 'root' else 'a'
        failure = StopIteration('user filter failure')
        def filter_(node):
            if node.name == target:
                raise failure
            return True
        try:
            names = [node.name for node in iterator(root, filter_=filter_)]
        except RuntimeError as observed:
            assert observed.__cause__ is failure, 'Original callback exception was not retained as cause'
            return {'exception': type(observed).__name__, 'original_cause': True,
                    'position': position}
        raise AssertionError('Filter error was swallowed; completed names=' + repr(names))

    def descendant_stopiteration(iterator):
        failure = StopIteration('user descendant stop failure')
        def stop(node):
            if node.name == 'a':
                raise failure
            return False
        try:
            names = [node.name for node in iterator(Lazy('root', (Lazy('a'), Lazy('b'))), stop=stop)]
        except RuntimeError as observed:
            assert observed.__cause__ is failure, 'Original callback cause was not preserved'
            return {'exception': 'RuntimeError', 'original_cause': True}
        raise AssertionError('Descendant stop error was swallowed: ' + repr(names))

    def bounded_render_lookahead():
        fetched = []
        def children():
            for index in range(128):
                fetched.append(index)
                yield Lazy(str(index))
        root = Lazy('root', children())
        rows = iter(RenderTree(root, style=AsciiStyle()))
        assert next(rows).node is root
        assert not fetched, 'Returning the root row fetched children'
        first = next(rows)
        assert first.node.name == '0' and first.pre == '|-- ' and first.fill == '|   '
        assert len(fetched) <= 2, 'Renderer fetched more than one sibling ahead'
        count_at_first_child = len(fetched)
        remaining = [row.node.name for row in rows]
        assert remaining == [str(i) for i in range(1, 128)]
        return {'fetched_before_first_child': count_at_first_child,
                'criterion': 'At most one sibling lookahead, with correct prefix and complete output'}

    def children_valueerror(iterator, position):
        failure = ValueError('user children accessor failure')
        class Failing:
            name = 'bad'
            @property
            def children(self):
                raise failure
        failing = Failing()
        root = failing if position == 'root' else Lazy('root', (failing, Lazy('safe')))
        try:
            list(iterator(root))
        except ValueError as observed:
            assert observed is failure, 'Original children-accessor error identity was lost'
            return {'exception': 'ValueError', 'original_identity': True, 'position': position}
        raise AssertionError('children accessor error was swallowed')

    def childiter_valueerror(delayed):
        failure = ValueError('user childiter failure')
        def failing_iterator():
            raise failure
            yield  # This function deliberately creates a failing generator.
        def transform(children):
            if delayed:
                return failing_iterator()
            raise failure
        try:
            list(RenderTree(Lazy('root', (Lazy('a'),)), childiter=transform))
        except ValueError as observed:
            assert observed is failure, 'Original childiter error identity was lost'
            return {'exception': 'ValueError', 'original_identity': True,
                    'failure_phase': 'iteration' if delayed else 'call'}
        raise AssertionError('childiter error was swallowed')

    checks = []
    for cls in (PreOrderIter, PostOrderIter):
        checks.append((f'lazy_dfs_{cls.__name__}',
                       lambda cls=cls: first_child_without_exhausting_siblings(cls)))
        checks.append((f'descendant_stop_StopIteration_{cls.__name__}',
                       lambda cls=cls: descendant_stopiteration(cls)))
        for position in ('root', 'child'):
            checks.append((f'filter_StopIteration_{cls.__name__}_{position}',
                           lambda cls=cls, position=position: filter_stopiteration(cls, position)))
    for cls in (PreOrderIter, PostOrderIter, RenderTree):
        for position in ('root', 'child'):
            checks.append((f'children_ValueError_{cls.__name__}_{position}',
                           lambda cls=cls, position=position: children_valueerror(cls, position)))
    for delayed in (False, True):
        checks.append((f'childiter_ValueError_{"iteration" if delayed else "call"}',
                       lambda delayed=delayed: childiter_valueerror(delayed)))
    checks.append(('render_bounded_sibling_lookahead', bounded_render_lookahead))
    probes = []
    for name, check in checks:
        try:
            probes.append({'id': name, 'pass': True, 'detail': check()})
        except Exception as exc:
            probes.append({'id': name, 'pass': False,
                           'detail': {'exception': type(exc).__name__, 'message': str(exc)[:500]}})

    diagnostic = {}
    for cls in (PreOrderIter, PostOrderIter):
        failure = StopIteration('legacy root stop callback')
        def stop(node):
            raise failure
        try:
            names = [node.name for node in cls(Lazy('root'), stop=stop)]
            diagnostic[cls.__name__] = {'outcome': 'completed', 'names': names}
        except Exception as exc:
            diagnostic[cls.__name__] = {'outcome': 'raised', 'exception': type(exc).__name__,
                                       'original_cause': exc.__cause__ is failure}
    result = {'status': 'completed', 'probes': probes,
              'pass': all(probe['pass'] for probe in probes),
              'diagnostics': {'root_stop_StopIteration': diagnostic,
                              'root_stop_note': 'Unscored: original 2.13.0 and reference v2 silently complete here; changing this behavior requires explicit scope adjudication.'}}
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
