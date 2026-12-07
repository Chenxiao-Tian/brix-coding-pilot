#!/usr/bin/env python3
"""Public exact cardinality and sum check; format alternatives also get review."""
import argparse
import json
from pathlib import Path

def integer(value):
    if isinstance(value,bool):raise ValueError('boolean is not an index or integer weight')
    if isinstance(value,int):return value
    if isinstance(value,str):return int(value.strip(),10)
    raise ValueError('expected an integer or decimal integer string')

def candidates(answer,n,weights):
    if isinstance(answer,list):
        yield 'bare_bits' if len(answer)==n and all(x in (0,1) for x in answer) else 'bare_indices',answer
    elif isinstance(answer,dict):
        for key in ['indices','selected_indices','subset','indices_one_based','indices_zero_based','bits','bitstring','mask','mask_hex','weights']:
            if key in answer and answer[key] is not None:yield key,answer[key]

def decode(kind,value,n,weights):
    if kind in ['bits','bitstring','bare_bits']:
        seq=list(value) if isinstance(value,(list,str)) else []
        if len(seq)!=n:raise ValueError('bit vector must have n entries, first entry selects index 1')
        if not all(x in (0,1,'0','1') for x in seq):raise ValueError('bit vector entries must be 0 or 1')
        return [i+1 for i,x in enumerate(seq) if x in (1,'1')]
    if kind in ['mask','mask_hex']:
        m=int(value,16) if kind=='mask_hex' and isinstance(value,str) else integer(value)
        if not 0<=m<(1<<n):raise ValueError('mask outside n-bit range; bit 0 selects index 1')
        return [i+1 for i in range(n) if (m>>i)&1]
    if not isinstance(value,list):raise ValueError('selected indices or weights must be an explicit list')
    numbers=[integer(x) for x in value]
    if kind=='weights':
        lookup={w:i+1 for i,w in enumerate(weights)}
        if len(lookup)!=len(weights):raise ValueError('nonunique public weights require index representation')
        try:return [lookup[w] for w in numbers]
        except KeyError:raise ValueError('submitted weight is not a public weight') from None
    if kind=='indices_zero_based':numbers=[x+1 for x in numbers]
    return numbers

def assess(instance,answer):
    weights=[int(w) for w in instance['weights_decimal']]
    n,k,target=instance['n'],instance['k'],int(instance['target_decimal'])
    checked=[]
    for kind,value in candidates(answer,n,weights):
        row={'representation':kind}
        try:
            indices=decode(kind,value,n,weights)
            row.update(count=len(indices),distinct_count=len(set(indices)))
            if len(indices)!=k or len(set(indices))!=k or any(i<1 or i>n for i in indices):
                row.update(valid=False,reason='need exactly k distinct indices in 1..n')
            else:
                total=sum(weights[i-1] for i in indices)
                row.update(valid=(total==target),sum_decimal=str(total),difference_decimal=str(total-target))
                if total==target:
                    row['indices_one_based']=indices;checked.append(row)
                    return {'status':'solved','checked':checked}
        except (ValueError,TypeError,OverflowError) as exc:
            row.update(valid=False,reason=str(exc),format_requires_review=True)
        checked.append(row)
    return {'status':'no_valid_subset_in_parsed_answer','checked':checked}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('answer',type=Path)
    p.add_argument('--instance',type=Path,default=Path(__file__).with_name('instance.json'))
    a=p.parse_args()
    try:result=assess(json.loads(a.instance.read_text()),json.loads(a.answer.read_text()))
    except (OSError,ValueError,TypeError,KeyError) as exc:result={'status':'answer_format_requires_review','error':str(exc)}
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result['status']=='solved' else 1 if result['status']=='no_valid_subset_in_parsed_answer' else 2)

if __name__=='__main__':main()
