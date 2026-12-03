import unittest
from weave import Engine, ContractError


def ins(ident, anchor, text, repeat=1):
    return dict(op='insert', id=ident, anchor=anchor, pattern=text, repeat=repeat)


class PublicTests(unittest.TestCase):
    def test_hidden_anchor_keeps_descendants_and_cursor_bias(self):
        e = Engine()
        a = e.commit(0, [ins('base', None, 'abcd')])
        left, right = e.cursor(a, 2, 'left'), e.cursor(a, 2, 'right')
        b = e.commit(a, [ins('z', ('base', 1), 'XY'), ins('a', ('base', 1), 'Q')])
        self.assertEqual(e.slice(b, 0, 7), 'abQXYcd')
        c = e.commit(b, [dict(op='hide', id='h', ranges=[('base', 1, 3)])])
        self.assertEqual(e.slice(c, 0, 5), 'aQXYd')
        self.assertEqual(e.resolve(c, left), 1)
        self.assertEqual(e.resolve(c, right), 4)
        self.assertEqual(e.rank(c, ('base', 1), 'before'), 1)
        self.assertEqual(e.rank(c, ('base', 1), 'after'), 1)
        self.assertEqual(e.rank(c, ('a', 0), 'after'), 2)
        d = e.commit(c, [dict(op='hide', id='full', ranges=[('base', 0, 4)])])
        self.assertEqual(e.length(d), 3)
        self.assertEqual(e.slice(d, 0, 3), 'QXY')
        self.assertEqual(e.resolve(d, left), 0)
        self.assertEqual(e.resolve(d, right), 3)
        self.assertEqual(e.slice(a, 0, 4), 'abcd')

    def test_overlapping_effects_and_idempotent_set(self):
        e = Engine()
        a = e.commit(0, [ins('base', None, 'abcd')])
        b = e.commit(a, [dict(op='hide', id='one', ranges=[('base', 0, 3), ('base', 1, 3)]), dict(op='hide', id='two', ranges=[('base', 1, 4)])])
        self.assertEqual(e.length(b), 0)
        q = Engine()
        q0 = q.commit(0, [ins('q', None, 'xy')])
        q1 = q.commit(q0, [dict(op='hide', id='h1', ranges=[('q', 0, 2)]), dict(op='hide', id='h2', ranges=[('q', 0, 2)])])
        q2 = q.commit(q1, [dict(op='set', id='h1', enabled=False)])
        self.assertEqual(q.length(q2), 0)
        c = e.commit(b, [dict(op='set', id='one', enabled=False)])
        self.assertEqual(e.slice(c, 0, 1), 'a')
        d = e.commit(c, [dict(op='set', id='one', enabled=False)])
        self.assertEqual(e.slice(d, 0, 1), 'a')
        f = e.commit(d, [dict(op='set', id='two', enabled=False)])
        self.assertEqual(e.slice(f, 0, 4), 'abcd')
        self.assertEqual(e.length(b), 0)

    def test_branches_atomic_failure_and_global_names(self):
        e = Engine()
        a = e.commit(0, [ins('base', None, 'abc')])
        b = e.commit(a, [ins('left', ('base', 0), 'L')])
        c = e.commit(a, [ins('right', ('base', 0), 'R')])
        self.assertEqual(e.slice(a, 0, 3), 'abc')
        self.assertEqual(e.slice(b, 0, 4), 'aLbc')
        self.assertEqual(e.slice(c, 0, 4), 'aRbc')
        with self.assertRaises(ContractError):
            e.commit(c, [ins('recoverable', None, 'X'), dict(op='set', id='missing', enabled=False)])
        d = e.commit(c, [ins('recoverable', None, 'X')])
        self.assertEqual(d, c + 1)
        with self.assertRaises(ContractError):
            e.commit(a, [ins('left', None, 'x')])
        with self.assertRaises(ContractError):
            e.rank(c, ('left', 0))
        e.release(b)
        with self.assertRaises(ContractError):
            e.length(b)
        self.assertEqual(e.length(a), 3)

    def test_nesting_limit_and_unicode_codepoints(self):
        e = Engine()
        edits = []
        for i in range(32):
            edits.append(ins(f'n{i}', None if i == 0 else (f'n{i-1}', 1), '😀a\u0301'))
        a = e.commit(0, edits)
        self.assertEqual(e.length(a), 96)
        self.assertEqual(e.slice(a, 0, 96), '😀a' * 32 + '\u0301' * 32)
        with self.assertRaises(ContractError):
            e.commit(a, [ins('too_deep', ('n31', 0), 'x')])
        b = e.commit(a, [dict(op='hide', id='outer', ranges=[('n0', 0, 3)])])
        self.assertEqual(e.length(b), 93)
        self.assertEqual(e.length(a), 96)

    def test_order_and_range_partition_metamorphism(self):
        a, b = Engine(), Engine()
        av = a.commit(0, [ins('base', None, 'abcdef')])
        bv = b.commit(0, [ins('base', None, 'abcdef')])
        edits = [ins('z', ('base', 2), 'Z'), ins('a', ('base', 2), 'A')]
        av = a.commit(av, edits)
        bv = b.commit(bv, list(reversed(edits)))
        self.assertEqual(a.slice(av, 0, 8), b.slice(bv, 0, 8))
        av = a.commit(av, [dict(op='hide', id='h', ranges=[('base', 1, 5)])])
        bv = b.commit(bv, [dict(op='hide', id='h', ranges=[('base', 3, 5), ('base', 1, 3), ('base', 2, 4)])])
        self.assertEqual(a.slice(av, 0, 4), b.slice(bv, 0, 4))
        self.assertEqual(a.slice(av, 0, 4), 'aAZf')

    def test_validation_and_empty_effect(self):
        e = Engine()
        a = e.commit(0, [])
        self.assertEqual(a, 1)
        b = e.commit(a, [dict(op='hide', id='empty', ranges=[]), dict(op='set', id='empty', enabled=False)])
        self.assertEqual(e.length(b), 0)
        cursor = e.cursor(b, 0, 'right')
        c = e.commit(b, [ins('q', None, 'q')])
        self.assertEqual(e.resolve(c, cursor), 1)
        for action in [lambda: e.length(True), lambda: e.select(c, True), lambda: e.slice(c, -1, 0), lambda: e.release(0), lambda: e.commit(c, [ins('bad', None, 'x', True)])]:
            with self.assertRaises(ContractError):
                action()


if __name__ == '__main__':
    unittest.main()
