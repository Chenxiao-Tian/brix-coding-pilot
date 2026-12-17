"""Structural variants: new numbers of modes, scales, lines and response orders.
The temporary solver sees only the four new public inputs, never these settings.
"""
import json
from additional import test
cases=[(31001,139,3,15,30,[5,7,9]),(31002,144,6,8,33,[9,5,3]),(31003,158,8,29,32,[7,11,5])]
errors=0
for seed,m,pair,single,nlines,orders in cases:
    try:
        a=test(seed,m=m,pair=pair,single=single,nlines=nlines,orders=orders)
    except Exception as e:
        a={'seed':seed,'error':repr(e)}
        errors+=1
    print(json.dumps(a),flush=True)
raise SystemExit(int(errors>0))
