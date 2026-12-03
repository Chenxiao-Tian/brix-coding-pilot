"""Small public examples; not an exhaustive conformance suite."""
import copy,math,unittest
import numpy as np
from patchfluxt import solve


def closed_problem():
    p={'schema':'patchflux-t/1','initial':{'geometry':[.08,-.04],'cells':[{'id':'old','level':0,'x':0,'y':0,'degree':0,'orientation':5,'capacity':1.1,'pressure':[.25]}]},'steps':[],'regularization':.017,'directions':[]}
    for n,(geometry,tau,chi) in enumerate([([-.1,.06],-.35,.1),([.12,-.02],-.1,-.2)]):
        p['steps'].append({'geometry':geometry,'log_dt':tau,'cells':[{'id':f'new{n}','level':0,'x':0,'y':0,'degree':0,'orientation':3*n,'theta':[.1,-.1,.05,.2,chi]}],'boundary':{s:{'kind':'flux','coefficients':[0.]} for s in ('left','right','bottom','top')},'source':[[.3]],'observations':[{'cell':f'new{n}','xi':.1,'eta':-.2,'field':'p','target':.4,'weight':.8}]})
    p['directions']=[{'initial_geometry':[.3,-.1],'steps':[{'material':[[.1,-.2,.15,.2,-.3]],'geometry':[.2,-.1],'log_dt':.4},{'material':[[-.1,.3,-.2,-.1,.2]],'geometry':[-.2,.3],'log_dt':-.2}]}]
    return p


def flatten(d):
    v=list(d['initial_geometry'])
    for s in d['steps']:v.extend(x for row in s['material'] for x in row);v.extend(s['geometry']);v.append(s['log_dt'])
    return np.array(v)


def parameters(p):
    return np.array(p['initial']['geometry']+[x for s in p['steps'] for x in s['cells'][0]['theta']+s['geometry']+[s['log_dt']]])


def scalar_loss(u,p):
    mass=1.1*.25*(1+(u[0]+u[1])/2);loss=.5*p['regularization']*np.dot(u,u);pressures=[]
    for n,s in enumerate(p['steps']):
        offset=2+8*n;theta=u[offset:offset+5];a,b,tau=u[offset+5:offset+8];dt=np.exp(tau)
        mass+=.3*dt;pressure=mass/(np.exp(theta[4])*(1+(a+b)/2));pressures.append(pressure);loss+=.5*dt*.8*(pressure-.4)**2
    return loss,pressures,mass


def scalar_gradient(u,p):
    g=[]
    for i in range(len(u)):
        z=u.astype(complex);z[i]+=1e-25j;g.append(scalar_loss(z,p)[0].imag/1e-25)
    return np.array(g)


class PublicTests(unittest.TestCase):
    def assertScalarClose(self,actual,expected):
        self.assertLessEqual(abs(actual-expected),2e-7*(1+abs(expected)))
    def test_closed_mean_history(self):
        p=closed_problem();old=copy.deepcopy(p);r=solve(p);u=parameters(p);expected,pressures,mass=scalar_loss(u,p)
        self.assertEqual(p,old);self.assertEqual(r['schema'],'patchflux-t-result/1')
        self.assertScalarClose(r['objective'],expected);self.assertScalarClose(r['initial_stored_mass'],.2805)
        for s,pressure in zip(r['steps'],pressures):
            self.assertTrue(np.allclose(s['cells'][0]['flux'],0,rtol=0,atol=2e-7));self.assertScalarClose(s['cells'][0]['pressure'][0],pressure)
        self.assertScalarClose(r['steps'][-1]['stored_mass'],mass)
        self.assertTrue(np.allclose(flatten(r['gradient']),scalar_gradient(u,p),rtol=2e-7,atol=2e-7))
        v=flatten(p['directions'][0]);h=3e-4;g=[scalar_gradient(u+k*h*v,p) for k in (2,1,-1,-2)];hv=(-g[0]+8*g[1]-8*g[2]+g[3])/(12*h)
        self.assertTrue(np.allclose(flatten(r['hessian_products'][0]),hv,rtol=2e-6,atol=2e-6))
    def test_invalid_numeric_types(self):
        for value in (True,float('inf'),float('nan'),10**400):
            with self.subTest(value=str(value)[:20]):
                p=closed_problem();p['steps'][0]['cells'][0]['theta'][0]=value
                with self.assertRaises(ValueError):solve(p)
    def test_no_observations(self):
        p=closed_problem();p['regularization']=0.;p['directions']=[]
        for s in p['steps']:s['observations']=[]
        r=solve(p);self.assertScalarClose(r['objective'],0.);self.assertTrue(np.allclose(flatten(r['gradient']),0,rtol=0,atol=2e-7));self.assertEqual(r['hessian_products'],[])
if __name__=='__main__':unittest.main()
