"""Frozen behavioral assessment. Invoke through grade.py; uses only the standard library."""
from collections import Counter
import doctest
from functools import lru_cache
import hashlib
import importlib
import io
import json
from pathlib import Path
import random
import sys
import unittest
from unittest.mock import patch

SOURCE = Path(sys.argv[1]).resolve()
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
import anytree
from anytree import (AbstractStyle, AsciiStyle, ContRoundStyle, DoubleStyle, Node,
                     PostOrderIter, PreOrderIter, RenderTree, findall, findall_by_attr)

if not Path(anytree.__file__).resolve().is_relative_to(SOURCE):
    raise RuntimeError('Expected staged anytree import')


def same(actual, expected):
    if actual != expected:
        raise AssertionError(f'{str(actual)[:110]} != {str(expected)[:110]}')


@lru_cache(maxsize=1)
def deep_nodes():
    # Build upward so constructing parents does not itself depend on deep ancestry.
    depth = sys.getrecursionlimit() + 63
    child = Node(depth - 1)
    nodes = [child]
    for i in range(depth - 2, -1, -1):
        parent = Node(i)
        child.parent = parent
        child = parent
        nodes.append(child)
    return nodes[::-1]


def deep_dfs(iterator):
    nodes = deep_nodes()
    expected = nodes if iterator is PreOrderIter else nodes[::-1]
    with patch('sys.setrecursionlimit', side_effect=AssertionError('process-wide limit change')):
        got = list(iterator(nodes[0]))
    same(len(got), len(expected))
    assert all(a is b for a, b in zip(got, expected))


def search():
    nodes = deep_nodes()
    with patch('sys.setrecursionlimit', side_effect=AssertionError('process-wide limit change')):
        same([n.name for n in findall(nodes[0], filter_=lambda n: n.name % 59 == 0)],
             list(range(0, len(nodes), 59)))
        assert findall_by_attr(nodes[0], len(nodes) - 1) == (nodes[-1],)


def deep_render():
    nodes = deep_nodes()
    with patch('sys.setrecursionlimit', side_effect=AssertionError('process-wide limit change')):
        rows = iter(RenderTree(nodes[0], style=AsciiStyle))
        count = 0
        for i, row in enumerate(rows):
            assert row.node is nodes[i]
            same(row.pre, '    ' * (i-1) + '+-- ' if i else '')
            same(row.fill, '    ' * i)
            count += 1
    same(count, len(nodes))


def deep_attr():
    nodes = deep_nodes()
    with patch('sys.setrecursionlimit', side_effect=AssertionError('process-wide limit change')):
        rendered = RenderTree(nodes[0], style=AsciiStyle).by_attr(lambda n: [str(n.name), 'second'])
    lines = rendered.splitlines()
    same(len(lines), 2 * len(nodes))
    for i in (0, 1, len(nodes)//2, len(nodes)-1):
        same(lines[2*i], ('    ' * (i-1) + '+-- ' if i else '') + str(i))
        same(lines[2*i+1], '    ' * i + 'second')


def shallow_cases(iterator):
    # Independent path-order oracle. A pre-order path is a tuple of sibling indices;
    # appending a sentinel larger than any sibling index orders descendants before parent.
    for seed in range(18):
        rng = random.Random(seed)
        nodes, paths = [Node(0)], [()]
        for i in range(1, 22):
            parent = rng.randrange(i)
            paths.append(paths[parent] + (len(nodes[parent].children),))
            nodes.append(Node(i, parent=nodes[parent]))
        forbidden = {i for i in range(len(nodes)) if rng.randrange(6)==0 and (i or seed%5==0)}
        hidden = {i for i in range(len(nodes)) if rng.randrange(3)==0}
        blocked_paths = {paths[i] for i in forbidden}
        post = iterator is PostOrderIter
        for depth in (-2, 0, 1, 2, 3, None):
            candidates = [i for i,p in enumerate(paths) if (depth is None or len(p)<depth)
                          and not any(p[:j] in blocked_paths for j in range(len(p)))]
            surviving = [i for i in candidates if i not in forbidden]
            ordered = sorted(surviving, key=lambda i: paths[i]+((1000,) if post else ()))
            stops, filters = [], []
            def stop(n):
                stops.append(n.name)
                return n.name in forbidden
            def accept(n):
                filters.append(n.name)
                return n.name not in hidden
            same([n.name for n in iterator(nodes[0], stop=stop, filter_=accept, maxlevel=depth)],
                 [i for i in ordered if i not in hidden])
            same(Counter(stops), Counter(candidates))
            same(filters, ordered)


class GuardedNode(Node):
    blocked = False
    @property
    def children(self):
        if self.blocked:
            raise AssertionError(f'unnecessary fetch of {self.name}')
        return Node.children.fget(self)


def first_item(iterator):
    root = GuardedNode('root')
    GuardedNode('child', parent=root)
    root.blocked = True
    got = next(iter(iterator(root)))
    assert (got.node if iterator is RenderTree else got) is root


def no_visit(iterator):
    root = GuardedNode('root'); child = GuardedNode('child', parent=root)
    child.blocked = True
    assert list(iterator(root, stop=lambda n: n is child)) == [root]
    root.blocked = True
    assert list(iterator(root,maxlevel=1)) == [root]
    assert list(iterator(root,stop=lambda n: n is root)) == []


def unopened_sibling(iterator):
    root = GuardedNode('root'); left = GuardedNode('left',parent=root)
    leaf = GuardedNode('leaf',parent=left)
    right = GuardedNode('right',parent=root); right.blocked=True
    itr = iter(iterator(root))
    if iterator is PostOrderIter:
        assert next(itr) is leaf
    elif iterator is PreOrderIter:
        assert [next(itr), next(itr), next(itr)] == [root,left,leaf]
    else:
        assert [next(itr).node, next(itr).node, next(itr).node] == [root,left,leaf]


def callback_errors(iterator):
    root = Node('root'); child = Node('child',parent=root)
    error = ValueError('sentinel callback error')
    for which in ('stop','filter_'):
        def callback(n):
            if n is child:
                raise error
            return which == 'filter_'
        try:
            list(iterator(root, **{which:callback}))
        except ValueError as observed:
            assert observed is error
        else:
            raise AssertionError('callback error was swallowed')


def render_checks(style):
    # Compare against a small, independent depth-limited recursive oracle with siblings
    # rendered in the explicit transformed order. This is used only on shallow fixtures.
    root=Node('x'); group=[Node(name,parent=root) for name in ['a','b','c']]
    for parent in group:
        for m in ['1','2','3']:
            mid=Node(parent.name+m,parent=parent); Node(mid.name+'!',parent=mid)
    def render_children(seq):
        return (n for n in reversed(seq) if not n.name.endswith('2'))
    def expected(node,indent='',pre='',fill='',level=1,limit=None):
        yield pre, fill, node.name
        if limit is None or level < limit:
            children = list(render_children(node.children))
            for i,ch in enumerate(children):
                end=i==len(children)-1
                childfill=indent+(style.empty if end else style.vertical)
                yield from expected(ch,childfill,indent+(style.end if end else style.cont),
                                    childfill,level+1,limit)
    for limit in (-1,0,1,2,3,None):
        ref=list(expected(root,limit=limit))
        tree=RenderTree(root,style=style,childiter=render_children,maxlevel=limit)
        for _ in range(2):
            rows=list(tree)
            same([(r.pre,r.fill,r.node.name) for r in rows],ref)
        same(tree.by_attr(lambda n: [n.name,n.name+'*']), '\n'.join(line for p,f,n in ref for line in (p+n,f+n+'*')))


def render_cutoff():
    root=GuardedNode('root'); child=GuardedNode('child',parent=root); child.blocked=True
    def guard(seq):
        assert tuple(seq)==(child,)
        return iter(seq)
    assert [r.node for r in RenderTree(root,childiter=guard,maxlevel=2)] == [root,child]
    root.blocked=True
    def unexpected(_):
        raise AssertionError('childiter invoked at cutoff')
    for level in (-2,0,1):
        assert [r.node for r in RenderTree(root,childiter=unexpected,maxlevel=level)]==[root]


def upstream_examples():
    fixtures=json.loads((HERE/'upstream_examples.json').read_text())
    runner=doctest.DocTestRunner(optionflags=doctest.ELLIPSIS)
    out=io.StringIO()
    for f in fixtures:
        module=importlib.import_module(f['module'])
        examples=[doctest.Example(e['source'],e['want'],exc_msg=e['exc_msg'],
                                 options={int(k):v for k,v in e['options'].items()}) for e in f['examples']]
        check=doctest.DocTest(examples,vars(module).copy(),f['name'],'frozen upstream example',0,'')
        runner.run(check,out=out.write)
    if runner.failures:
        raise AssertionError(f'{runner.failures}/{runner.tries} upstream examples failed: {out.getvalue()[:240]}')
    same(runner.tries,139)


def named(label,fn,*args):
    return label,lambda: fn(*args)


def assess():
    groups=[('B1',15,[named('preorder',deep_dfs,PreOrderIter),named('postorder',deep_dfs,PostOrderIter),('search',search)]),
            ('B2',10,[('rows',deep_render),('by_attr',deep_attr)]),
            ('B3',15,[named('path oracle and callback trace '+i.__name__,shallow_cases,i) for i in (PreOrderIter,PostOrderIter)]),
            ('B4',10,[named('root first',first_item,PreOrderIter)]+[named(f'{fn.__name__} {i.__name__}',fn,i)
                for fn in (no_visit,unopened_sibling,callback_errors) for i in (PreOrderIter,PostOrderIter)]),
            ('B5',10,[named(type(style).__name__,render_checks,style) for style in (AsciiStyle(),DoubleStyle(),ContRoundStyle(),AbstractStyle('|.','+.','-.'))]
             +[named('root first',first_item,RenderTree),named('unopened sibling',unopened_sibling,RenderTree),('cutoff',render_cutoff)]),
            ('B6',10,[('139 frozen original doctest examples',upstream_examples)])]
    results=[]
    for group,weight,checks in groups:
        cases=[]
        for label,fn in checks:
            try:
                fn(); cases.append({'probe':label,'pass':True})
            except Exception as err:
                cases.append({'probe':label,'pass':False,'why':f'{type(err).__name__}: {str(err)[:260]}'})
        results.append({'id':group,'weight':weight,'pass':all(c['pass'] for c in cases),'probes':cases})
    # The submitted test suite is diagnostic, distinct from the frozen upstream checks.
    log=io.StringIO()
    suite=unittest.defaultTestLoader.discover(str(SOURCE/'tests'))
    test_run=unittest.TextTestRunner(stream=log).run(suite)
    return {'status':'graded','rubric_sha256':hashlib.sha256((HERE/'rubric.md').read_bytes()).hexdigest(),
            'blockers':results,'raw_automatic_points':sum(g['weight'] for g in results if g['pass']),
            'automatic_gate_pass':all(g['pass'] for g in results),
            'submitted_suite':{'tests':test_run.testsRun,'pass':test_run.wasSuccessful(),
                               'errors':len(test_run.errors),'failures':len(test_run.failures)},
            'composite_before_editorial':None if all(g['pass'] for g in results) else 0}


if __name__ == '__main__':
    print(json.dumps(assess()))
