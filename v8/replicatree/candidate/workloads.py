"""Published resource workload families, with independent small-state checks.

Run with a candidate directory on PYTHONPATH. The grader uses fresh seeds and
unchanged sizes; names, actors, choices and delivery order may vary by seed.
"""
import bisect
import random


def move(clock, actor, node, parent, deps=()):
    return {'id':[clock,actor],'deps':[list(x) for x in deps],'kind':'move','node':node,'parent':parent}


def show(clock, actor, node, value, deps=()):
    return {'id':[clock,actor],'deps':[list(x) for x in deps],'kind':'show','node':node,'value':value}


def enable(clock, actor, target, value, deps=()):
    return {'id':[clock,actor],'deps':[list(x) for x in deps]+[list(target)],'kind':'enable','target':list(target),'value':value}


class View:
    """Independent shallow-tree oracle for the resource cases."""
    def __init__(self, groups, nodes):
        self.groups=sorted(groups);self.children={g:[] for g in groups}
        self.parent={n:'ROOT' for n in nodes};self.shown={n:True for n in nodes}
    def relocate(self,node,parent):
        previous=self.parent[node]
        if previous!='ROOT' and self.shown[node]:self.children[previous].remove(node)
        self.parent[node]=parent
        if parent!='ROOT' and self.shown[node]:bisect.insort(self.children[parent],node)
    def display(self,node,value):
        if self.shown[node]==value:return
        parent=self.parent[node]
        if parent!='ROOT':
            if value:bisect.insort(self.children[parent],node)
            else:self.children[parent].remove(node)
        self.shown[node]=value
    def rank(self,node):
        if not self.shown[node]:return None
        parent=self.parent[node];index=self.groups.index(parent)
        return sum(1+len(self.children[g]) for g in self.groups[:index])+1+bisect.bisect_left(self.children[parent],node)
    def visible(self):return len(self.groups)+sum(map(len,self.children.values()))


def prepare_branch_merge(Engine,seed,small):
    rng=random.Random(seed);n,steps=(80,60) if small else (4000,4000)
    groups=[f'G{i:02d}' for i in range(8)];nodes=[f'N{i:06d}' for i in range(n)]
    rng.shuffle(nodes);eng=Engine(nodes+groups);view=View(groups,nodes)
    seed_events=[]
    for i,node in enumerate(nodes):
        g=groups[i%len(groups)];view.relocate(node,g);seed_events.append(move(i+1,'seed',node,g))
    current=eng.ingest(0,seed_events)
    choices=[(rng.choice(nodes),rng.choice(groups),rng.choice(groups)) for _ in range(steps)]
    retained=[]
    def run():
        nonlocal current
        observed=n
        for i,(node,a,b) in enumerate(choices):
            clock=n+10+2*i
            left=eng.ingest(current,[move(clock,'left',node,a)])
            right=eng.ingest(current,[move(clock,'right',node,b)])
            combined=eng.merge(left,right)
            reverse=eng.merge(right,left)
            assert eng.parent(left,node)==a and eng.parent(right,node)==b
            assert eng.parent(combined,node)==b and eng.parent(reverse,node)==b
            view.relocate(node,b);observed+=2
            expected_rank=view.rank(node)
            assert eng.rank(combined,node)==expected_rank
            assert eng.select(combined,expected_rank)==node
            assert eng.stats(combined)=={'observed':observed,'ready':observed,'pending':0,'visible':n+len(groups)}
            assert eng.explain(combined,[clock,'left'])=='applied'
            assert eng.explain(combined,[clock,'right'])=='applied'
            retained.append((combined,node,b,expected_rank,observed))
            eng.release(left);eng.release(right);eng.release(reverse)
            current=combined
    def verify():
        for rev,node,parent,rank,count in retained:
            assert eng.parent(rev,node)==parent
            assert eng.rank(rev,node)==rank
            assert eng.select(rev,rank)==node
            assert eng.stats(rev)['observed']==count
        return {'retained_merge_revisions':len(retained),'branch_orders_checked':2*steps}
    return eng,run,verify,{'nodes':n+len(groups),'fork_merge_rounds':steps,'retained_revisions':steps+2}


def prepare_retroactive(Engine,seed,small):
    rng=random.Random(seed);blocks,steps=(20,80) if small else (1800,6000)
    pairs=[(f'A{i:06d}',f'B{i:06d}') for i in range(blocks)];rng.shuffle(pairs)
    nodes=[n for pair in pairs for n in pair];eng=Engine(nodes);events=[];first=[];second=[]
    for i,(a,b) in enumerate(pairs):
        t=4*i+1
        e=[move(t,'base',a,b),move(t+1,'base',b,a),move(t+2,'base',a,'ROOT'),move(t+3,'base',b,'ROOT')]
        events+=e;first.append(tuple(e[0]['id']));second.append(tuple(e[1]['id']))
    current=eng.ingest(0,events);heads=first[:];enabled=[True]*blocks
    choices=[rng.randrange(blocks) for _ in range(steps)];retained=[]
    def run():
        nonlocal current
        for i,block in enumerate(choices):
            # Each new control disables the previous control in this block.
            # The resulting active state of its original move alternates.
            e=enable(4*blocks+1+i,'undo',heads[block],False)
            current=eng.ingest(current,[e]);heads[block]=tuple(e['id']);enabled[block]=not enabled[block]
            want='cycle' if enabled[block] else 'applied'
            assert eng.explain(current,second[block])==want
            assert eng.explain(current,first[block])==('applied' if enabled[block] else 'disabled')
            assert eng.explain(current,e['id'])=='control'
            a,b=pairs[block]
            assert eng.parent(current,a)=='ROOT' and eng.parent(current,b)=='ROOT'
            assert eng.stats(current)=={'observed':4*blocks+i+1,'ready':4*blocks+i+1,'pending':0,'visible':2*blocks}
            retained.append((current,first[block],second[block],enabled[block],a,b))
    def verify():
        for rev,aevent,bevent,active,a,b in retained:
            assert eng.explain(rev,aevent)==('applied' if active else 'disabled')
            assert eng.explain(rev,bevent)==('cycle' if active else 'applied')
            assert eng.parent(rev,a)=='ROOT' and eng.parent(rev,b)=='ROOT'
        return {'retained_undo_revisions':len(retained),'cycle_decisions_checked':2*steps}
    return eng,run,verify,{'nodes':2*blocks,'initial_actions':4*blocks,'retroactive_controls':steps,'retained_revisions':steps+2}


def prepare_causal_reorder(Engine,seed,small):
    rng=random.Random(seed);n,steps=(50,60) if small else (2400,3000)
    groups=[f'G{i:02d}' for i in range(6)];nodes=[f'N{i:06d}' for i in range(n)]
    eng=Engine(nodes+groups);view=View(groups,nodes)
    events=[]
    for i,node in enumerate(nodes):
        group=groups[i%len(groups)];view.relocate(node,group);events.append(move(i+1,'seed',node,group))
    current=eng.ingest(0,events);retained=[]
    choices=[(rng.choice(nodes),rng.choice(groups),bool(rng.randrange(2))) for _ in range(steps)]
    def run():
        nonlocal current
        observed=n
        for i,(node,group,visible) in enumerate(choices):
            t=n+10+4*i
            a=move(t,'action',node,group)
            b=show(t+1,'visible',node,visible)
            c=enable(t+2,'control',a['id'],False)
            d=enable(t+3,'control',c['id'],False)
            previous=current
            r1=eng.ingest(previous,[d]);r2=eng.ingest(r1,[b]);r3=eng.ingest(r2,[c]);r4=eng.ingest(r3,[a])
            assert eng.explain(r1,d['id'])=='pending' and eng.explain(r3,c['id'])=='pending'
            assert eng.stats(r3)['pending']==2
            assert eng.stats(r3)['observed']==observed+3
            assert eng.explain(r4,a['id'])=='applied'
            assert eng.explain(r4,c['id'])=='disabled' and eng.explain(r4,d['id'])=='control'
            view.relocate(node,group);view.display(node,visible);observed+=4
            assert eng.parent(r4,node)==group and eng.shown(r4,node)==visible
            expected_rank=view.rank(node)
            assert eng.rank(r4,node)==expected_rank
            if expected_rank is not None:assert eng.select(r4,expected_rank)==node
            assert eng.stats(r4)=={'observed':observed,'ready':observed,'pending':0,'visible':view.visible()}
            if i%50==0:retained.append((r4,node,group,visible,expected_rank,observed))
            elif previous not in {x[0] for x in retained}:eng.release(previous)
            eng.release(r1);eng.release(r2);eng.release(r3)
            current=r4
    def verify():
        for rev,node,parent,shown,rank,observed in retained:
            assert eng.parent(rev,node)==parent and eng.shown(rev,node)==shown
            assert eng.rank(rev,node)==rank
            assert eng.stats(rev)['observed']==observed
        return {'delivery_rounds':steps,'pending_transitions_checked':3*steps,'historical_views_checked':len(retained)}
    return eng,run,verify,{'nodes':n+len(groups),'delivery_rounds':steps,'delivered_operations':4*steps,'max_temporarily_missing':2}


CASES={'branch_merge':prepare_branch_merge,'retroactive':prepare_retroactive,'causal_reorder':prepare_causal_reorder}


def prepare(Engine,case,seed=0,small=False):return CASES[case](Engine,seed,small)
