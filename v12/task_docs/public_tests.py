#!/usr/bin/env python3
"""Small public, cross-module examples; no pytest dependency."""
from pathlib import Path
import argparse
import copy
import json
import math
import pickle
import resource
import sys
import time
import unittest

from source_guard import verify_sympy_origins


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--project',type=Path,default=Path(__file__).parent/'project')
    parser.add_argument('--report',type=Path)
    options = parser.parse_args()
    sys.dont_write_bytecode = True
    sys.path.insert(0,str(options.project.resolve()))
    import sympy as s
    import numpy as np
    from sympy.core.symbol import Str
    verify_sympy_origins(options.project)
    x,y,u,v,t,z = s.symbols('x y u v t z')

    class LetExamples(unittest.TestCase):
        def test_sequential_scope_and_capture(self):
            e=s.Let(((x,y),(y,x+1)),x+y)
            self.assertEqual(e.free_symbols,{y})
            self.assertEqual(e.bound_symbols,[x,y])
            self.assertEqual(e.doit(),2*y+1)
            nested=s.Let(((u,x+1),),s.Let(((u,u+y),),u**2))
            self.assertEqual(nested.doit(),(x+y+1)**2)
            partial=nested.doit(deep=False)
            self.assertTrue(getattr(partial,'bindings',()))
            self.assertTrue(hasattr(partial,'body'))
            self.assertEqual(s.expand(partial.doit()-(x+y+1)**2),0)
            e=s.Let(((y,x+1),),y*x)
            self.assertEqual(e.subs(x,y).doit(),(y+1)*y)
            self.assertEqual(e.subs({x:y,y:x},simultaneous=True).doit(),(y+1)*y)
            self.assertEqual(e.subs([(x,y),(y,x)]).doit(),(x+1)*x)
            self.assertEqual((e+x).subs(x,y,simultaneous=True).doit(),(y+1)*y+y)

        def test_validation_and_structural_replacement(self):
            self.assertEqual(s.Let((),x+1),x+1)
            self.assertEqual(s.Let(((u,x),),3).free_symbols,{x})
            e=s.Let(((u,x+1),),u+y)
            self.assertEqual(e.xreplace({u:v}),s.Let(((v,x+1),),v+y))
            self.assertEqual(e.xreplace({x:u}).doit(),u+y+1)
            with self.assertRaises(ValueError):e.xreplace({u:s.Integer(2)})
            with self.assertRaises(ValueError):s.Let(((u,1),(u,2)),u)
            with self.assertRaises(ValueError):s.Let(((s.Symbol('p',positive=True),1),),x)
            with self.assertRaises(ValueError):s.Let(((s.Symbol('n',commutative=False),1),),x)
            A=s.MatrixSymbol('A',2,2); B=s.MatrixSymbol('B',2,3)
            with self.assertRaises(ValueError):s.Let(((A,B),),A)
            with self.assertRaises(ValueError):s.Let(((u,A),),u)
            with self.assertRaises(ValueError):s.Let(((A,x),),A)

        def test_serialization_alpha_and_dummy(self):
            d=s.Dummy('d')
            q=s.Symbol('_let_bound_0')
            objects=[s.Let(((u,x),(q,u+1)),u+q),s.Let(((d,x+1),),d**2),
                s.Let(((u,x+1),),s.Let(((u,u+y),),u**2))]
            A=s.MatrixSymbol('A',2,2); M=s.MatrixSymbol('M',2,2)
            objects.append(s.Let(((M,x*A),),M.T*M))
            for e in objects:
                self.assertEqual(e.func(*e.args),e)
                self.assertEqual(copy.copy(e),e)
                self.assertEqual(copy.deepcopy(e),e)
                self.assertEqual(pickle.loads(pickle.dumps(e)),e)
                self.assertEqual(eval(s.srepr(e),dict(vars(s),Str=Str)),e)
                self.assertTrue(e.dummy_eq(e.as_dummy()))
                self.assertEqual(e.as_dummy().free_symbols,e.free_symbols)
                self.assertEqual(e.as_dummy().doit(),e.doit())
            self.assertTrue(s.Let(((u,x+1),),u*u).dummy_eq(s.Let(((v,x+1),),v*v)))
            self.assertFalse(s.Let(((u,x+1),),u*u).dummy_eq(s.Let(((v,y+1),),v*v)))

        def test_matrix_value_gradient_hessian_and_trace(self):
            A=s.MatrixSymbol('A',2,2); M=s.MatrixSymbol('M',2,2)
            e=s.Let(((M,x*A+A.T),(t,s.Trace(M)),(u,y*y+t)),u*M)
            self.assertIsInstance(e,s.MatrixExpr)
            self.assertEqual(e.shape,(2,2))
            outputs=[e,s.diff(e,x),s.diff(e,y),s.diff(e,x,x),s.diff(e,x,y),s.diff(e,y,y)]
            a=np.array([[1.,2.],[0.,1.]])
            xx,yy=.2,.3
            m=xx*a+a.T; c=yy*yy+np.trace(m); tr=np.trace(a)
            expected=[c*m,tr*m+c*a,2*yy*m,2*tr*a,2*yy*a,2*m]
            for cse in (False,True):
                for dummify in (False,True):
                    f=s.lambdify((x,y,A),pickle.loads(pickle.dumps(outputs)),
                                 modules='numpy',cse=cse,dummify=dummify)
                    actual=f(xx,yy,a)
                    for got,want in zip(actual,expected):
                        self.assertEqual(np.asarray(got).shape,(2,2))
                        np.testing.assert_allclose(got,want,rtol=2e-10,atol=2e-10)
            self.assertEqual(s.expand(s.Let(((M,x*A),),M.T*M)[0,1].doit()-(x*x*A.T*A)[0,1]),0)
            substituted=e.subs(A,M)
            self.assertEqual(substituted.free_symbols,{x,y,M})

        def test_scalar_native_composition_and_cse(self):
            e=s.Let(((u,x+y*y),(v,s.sin(u)+s.cos(u))),s.exp(v/5)+u*v)
            composed=s.sin(e)+e**2
            expected=s.sin(e.doit())+e.doit()**2
            for symbols in ((),(x,),(x,y),(y,x),(y,y)):
                got=s.diff(composed,*symbols) if symbols else composed
                want=s.diff(expected,*symbols) if symbols else expected
                target=float(want.subs({x:.2,y:-.3}).evalf())
                for cse in (False,True):
                    f=s.lambdify((x,y),got,'math',cse=cse,dummify=True)
                    self.assertAlmostEqual(f(.2,-.3),target,places=10)
            replacements,reduced=s.cse([e,e+1,s.sin(x)+s.sin(x)**2])
            available=set().union(*(i.free_symbols for i in [e,e+1,s.sin(x)+s.sin(x)**2]))
            for target,rhs in replacements:
                self.assertLessEqual(rhs.free_symbols,available)
                available.add(target)
            for result in reduced:self.assertLessEqual(result.free_symbols,available)

        def test_binders_namespaces_vectorization_and_nested_arguments(self):
            inner=s.Let(((t,t+x),),t*t+y)
            for wrapper in (s.Sum(inner,(t,1,3)),s.Integral(inner,(t,0,1))):
                changed=wrapper.subs(x,y+1)
                target=wrapper.func(inner.doit().subs(x,y+1),*wrapper.limits).doit()
                self.assertEqual(s.expand(changed.doit()-target),0)
            lam=s.Lambda(t,inner)
            self.assertEqual(lam.subs(x,y+1).free_symbols,{y})
            badname=s.Symbol('argument with spaces')
            collision=s.Symbol('sin')
            e=s.Let(((collision,s.sin(badname)),(u,collision+x)),u**2+y)
            for cse in (False,True):
                for dummify in (False,True):
                    f=s.lambdify(((badname,x),y),e,'numpy',cse=cse,dummify=dummify)
                    points=np.array([.2,.3,.4])
                    np.testing.assert_allclose(f((points,.5),.2),(np.sin(points)+.5)**2+.2)
            callback=s.Function('callback')
            e=s.Let(((u,callback(x)),),u**2)
            f=s.lambdify(x,e,[{'callback':lambda value:value+3},'math'])
            self.assertEqual(f(2),25)

    started=time.process_time()
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(LetExamples))
    origins=verify_sympy_origins(options.project)
    report=dict(kind='public_feature_tests',status='PASS' if result.wasSuccessful() else 'FUNCTIONAL_FAIL',
        tests_run=result.testsRun,failures=[(str(t),text) for t,text in result.failures],
        errors=[(str(t),text) for t,text in result.errors],cpu_seconds=time.process_time()-started,
        max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        sympy_module_origins=origins)
    if options.report:
        if options.report.exists():raise RuntimeError('Refusing to overwrite public-test evidence')
        options.report.parent.mkdir(parents=True,exist_ok=True)
        options.report.write_text(json.dumps(report,indent=2)+'\n')
    return 0 if result.wasSuccessful() else 1


if __name__=='__main__':
    raise SystemExit(main())
