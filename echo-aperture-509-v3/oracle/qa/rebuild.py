"""Check reproducibility of physical bench inputs in a temporary directory."""
from pathlib import Path
import json,sys,tempfile
import numpy as np
qa=Path(__file__).resolve().parent
sys.path.insert(0,str(qa.parent/'reference'))
from generate import create
from make_plate import make
def same(A):
    return {min(tuple(z),tuple(-z%61)) for z in A}
if __name__=='__main__':
    p=qa.parent/'public'
    a=json.loads((qa.parent/'reference/answer.json').read_text())
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)
        X,H=create(int((qa/'seed.txt').read_text()),root)
        L,R,h,d,b=make(int((qa/'plate_seed.txt').read_text()),root)
        assert np.array_equal(X,a['X']) and np.array_equal(H,a['strides'])
        for name in ('input.json','plate.json'):
            assert json.loads((root/name).read_text())==json.loads((p/name).read_text())
        for name in ('traces.npz','plate.npz'):
            with np.load(root/name) as r,np.load(p/name) as q:
                assert set(r.files)==set(q.files)
                for key in r.files:
                    assert r[key].dtype==q[key].dtype and np.array_equal(r[key],q[key])
        steps=np.array(a['steps'])
        scale=int(h[0])*pow(int(steps[0]),-1,61)%61
        assert np.all((h-steps*scale)*(h+steps*scale)%61==0)
        assert same(R*scale%61)==same(np.array(a['plate']))
        print(json.dumps(dict(inputs_reconstructed=4,element_rows=26,plate_paths=len(R)*2,
              equal_up_to_scale=True,plate_scale_mod_sign=min(scale,61-scale))))
