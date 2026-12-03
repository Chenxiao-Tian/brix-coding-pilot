"""Public examples use exactly the component tolerances in TASK.md."""
from pathlib import Path
import copy,json,math,unittest
from contactflux import solve

ROOT=Path(__file__).resolve().parent
TOL={'value':2e-7,'first':5e-7,'second':3e-6}


class ContactFluxTests(unittest.TestCase):
    def check_case(self,name):
        problem=json.loads((ROOT/'examples'/f'{name}.input.json').read_text())
        expected=json.loads((ROOT/'examples'/f'{name}.expected.json').read_text())
        before=copy.deepcopy(problem);actual=solve(problem)
        self.assertEqual(problem,before)
        self.assertEqual(set(actual),{'schema','states','objective'})
        self.assertEqual(actual['schema'],'contactflux-v11')
        self.assertEqual(len(actual['states']),len(expected['states']))
        for got,want in zip(actual['states'],expected['states']):
            self.assertEqual(set(got),set(TOL))
            for name,tolerance in TOL.items():
                self.assertEqual(len(got[name]),len(want[name]))
                for a,b in zip(got[name],want[name]):
                    self.assertEqual(len(a),2)
                    for x,y in zip(a,b):
                        self.assertTrue(type(x) in (int,float) and math.isfinite(x))
                        self.assertLessEqual(abs(x-y),tolerance*(1+abs(y)))
        for x,y,tolerance in zip(actual['objective'],expected['objective'],(5e-7,2e-6,1e-5)):
            self.assertLessEqual(abs(x-y),tolerance*(1+abs(y)))

    def test_constant_physical_field(self):self.check_case('constant')
    def test_mixed_contact(self):self.check_case('mixed_contact')
    def test_malformed_inputs(self):
        base=json.loads((ROOT/'examples/constant.input.json').read_text())
        cases=[]
        p=copy.deepcopy(base);p['grid'][0]=True;cases.append(p)
        p=copy.deepcopy(base);p['grid'][0]=10**1000;cases.append(p)
        p=copy.deepcopy(base);p['density'][0][0]=float('nan');cases.append(p)
        p=copy.deepcopy(base);p['steps'][0]['gamma'][0]=['0','-1','0'];cases.append(p)
        class Key(str):pass
        p={Key(k) if k=='grid' else k:v for k,v in copy.deepcopy(base).items()};cases.append(p)
        for p in cases:
            with self.assertRaises(ValueError):solve(p)


if __name__=='__main__':unittest.main()
