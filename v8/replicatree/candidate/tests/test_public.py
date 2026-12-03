import unittest
from replicatree import Engine, ContractError


def mv(t,a,node,parent,deps=()):return dict(id=[t,a],deps=list(deps),kind='move',node=node,parent=parent)
def ctl(t,target,value=False,deps=()):return dict(id=[t,'u'],deps=list(deps)+[list(target)],kind='enable',target=list(target),value=value)


class PublicTests(unittest.TestCase):
    def test_cycle_decision_changes_after_selective_undo(self):
        e=Engine(['a','b']);r=e.ingest(0,[mv(1,'m','a','b'),mv(2,'m','b','a')])
        self.assertEqual(e.explain(r,[2,'m']),'cycle')
        r2=e.ingest(r,[ctl(3,[1,'m'])])
        self.assertEqual(e.parent(r2,'b'),'a');self.assertEqual(e.explain(r2,[2,'m']),'applied')
        self.assertEqual(e.parent(r,'a'),'b')

    def test_undo_of_undo_and_latest_active_control(self):
        e=Engine(['a','b']);r=e.ingest(0,[mv(1,'m','a','b'),ctl(2,[1,'m']),ctl(3,[2,'u'])])
        self.assertEqual(e.parent(r,'a'),'b');self.assertEqual(e.explain(r,[2,'u']),'disabled')
        r2=e.ingest(r,[ctl(4,[2,'u'],True)])
        self.assertEqual(e.parent(r2,'a'),'ROOT')
        r3=e.ingest(r2,[ctl(5,[4,'u'])])
        self.assertEqual(e.parent(r3,'a'),'b')

    def test_pending_closure_and_out_of_order_delivery(self):
        e=Engine(['a','b']);a=mv(1,'m','a','b');b=ctl(2,[1,'m']);c=ctl(3,[2,'u'])
        r=e.ingest(0,[c,b]);self.assertEqual(e.stats(r),dict(observed=2,ready=0,pending=2,visible=2))
        r2=e.ingest(r,[a]);self.assertEqual(e.stats(r2)['pending'],0)
        self.assertEqual(e.parent(r2,'a'),'b');self.assertEqual(e.explain(r2,b['id']),'disabled')

    def test_same_clock_actor_order_and_merge_convergence(self):
        e=Engine(['a','b','c']);l=e.ingest(0,[mv(1,'left','a','b')]);r=e.ingest(0,[mv(1,'right','a','c')])
        x=e.merge(l,r);y=e.merge(r,l)
        self.assertEqual(e.parent(x,'a'),'c');self.assertEqual(e.export(x),e.export(y))
        self.assertEqual(e.slice(x,0,3),['b','c','a'])

    def test_hidden_ancestor_and_moving_a_child_out(self):
        e=Engine(['a','b','c']);r=e.ingest(0,[mv(1,'m','a','b'),dict(id=[2,'m'],deps=[],kind='show',node='b',value=False)])
        self.assertTrue(e.shown(r,'a'));self.assertIsNone(e.rank(r,'a'))
        self.assertEqual(e.slice(r,0,1),['c'])
        r2=e.ingest(r,[mv(3,'m','a','ROOT')]);self.assertEqual(e.slice(r2,0,2),['a','c'])

    def test_atomic_conflict_and_revision_local_ids(self):
        e=Engine(['a','b','c']);l=e.ingest(0,[mv(1,'m','a','b')]);r=e.ingest(0,[mv(1,'m','a','c')])
        with self.assertRaises(ContractError):e.merge(l,r)
        self.assertEqual(e.parent(l,'a'),'b');self.assertEqual(e.parent(r,'a'),'c')
        with self.assertRaises(ContractError):e.ingest(l,[mv(2,'m','b','c'),mv(1,'m','a','c')])
        again=e.ingest(l,[]);self.assertEqual(again,3)

    def test_duplicate_canonicalization_and_caller_mutation(self):
        e=Engine(['a','b']);a=mv(1,'m','a','b');b=ctl(2,[1,'m'],deps=[[1,'m']]);r=e.ingest(0,[a,b,a])
        a['parent']='ROOT';b['value']=True
        out=e.export(r);self.assertEqual(len(out),2);self.assertEqual(out[1]['deps'],[[1,'m']])
        out[0]['parent']='ROOT';self.assertEqual(e.export(r)[0]['parent'],'b')
        self.assertEqual(e.parent(r,'a'),'ROOT')

    def test_validation_and_release(self):
        e=Engine(['a']);r=e.ingest(0,[]);e.release(r)
        for f in [lambda:e.stats(r),lambda:e.release(0),lambda:e.select(0,True),lambda:e.parent(0,'ROOT'),lambda:e.ingest(0,[mv(1,'m','a','ROOT',[[1,'a']])])]:
            with self.assertRaises(ContractError):f()
        self.assertEqual(e.stats(0)['visible'],1)


if __name__=='__main__':unittest.main()
