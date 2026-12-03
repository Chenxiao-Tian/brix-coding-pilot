"""Correct dense starting point. Retains operation dictionaries and replays."""
import re
from copy import deepcopy

ROOT='ROOT'


class ContractError(ValueError): pass


def _need(ok):
    if not ok: raise ContractError('invalid request')


def _node(x):
    _need(type(x) is str and re.fullmatch(r'[A-Za-z0-9_-]{1,64}',x) is not None)
    return x


def _key(x):
    _need(type(x) in (list,tuple) and len(x)==2)
    a,b=x
    _need(type(a) is int and 0<a<2**63 and type(b) is str and re.fullmatch(r'[A-Za-z0-9_-]{1,32}',b) is not None)
    return a,b


def _event(e,names):
    _need(type(e) is dict and type(e.get('kind')) is str)
    fields={'move':{'node','parent'},'show':{'node','value'},'enable':{'target','value'}}
    k=e['kind'];_need(k in fields and set(e)=={'id','deps','kind'}|fields[k])
    oid=_key(e['id']);_need(type(e['deps']) in (list,tuple))
    deps=tuple(sorted(set(_key(x) for x in e['deps'])))
    _need(all(x[0]<oid[0] for x in deps))
    if k=='move':
        a,b=_node(e['node']),_node(e['parent']);_need(a in names and b in names|{ROOT})
    elif k=='show':
        a,b=_node(e['node']),e['value'];_need(a in names and type(b) is bool)
    else:
        a,b=_key(e['target']),e['value'];_need(a in deps and type(b) is bool)
    return oid,(deps,k,a,b)


def _wire(key,event):
    deps,kind,a,b=event
    out={'id':list(key),'deps':[list(x) for x in deps],'kind':kind}
    if kind=='move':out.update(node=a,parent=b)
    elif kind=='show':out.update(node=a,value=b)
    else:out.update(target=list(a),value=b)
    return out


class Engine:
    def __init__(self,nodes):
        _need(type(nodes) in (list,tuple))
        self.names=frozenset(_node(x) for x in nodes)
        _need(len(self.names)==len(nodes) and ROOT not in self.names)
        self.versions={0:{}};self.next=1

    def _version(self,v):
        _need(type(v) is int and v in self.versions)
        return self.versions[v]

    def _save(self,ops):
        v=self.next;self.next+=1;self.versions[v]=ops
        return v

    def ingest(self,base,events):
        ops=self._version(base).copy();_need(type(events) in (list,tuple))
        for raw in events:
            k,e=_event(raw,self.names)
            _need(k not in ops or ops[k]==e);ops[k]=e
        return self._save(ops)

    def merge(self,left,right):
        ops=self._version(left).copy()
        for k,e in self._version(right).items():
            _need(k not in ops or ops[k]==e);ops[k]=e
        return self._save(ops)

    def _state(self,revision):
        ops=self._version(revision);ready={}
        for k,e in sorted(ops.items()):
            if all(x in ready for x in e[0]):ready[k]=e
        enabled={k:True for k in ready};seen=set()
        for k,e in sorted(ready.items(),reverse=True):
            if e[1]=='enable' and enabled[k] and e[2] not in seen:
                enabled[e[2]]=e[3];seen.add(e[2])
        parent=dict.fromkeys(self.names,ROOT);shown=dict.fromkeys(self.names,True)
        verdict={k:'pending' for k in ops}
        for k,e in sorted(ready.items()):
            _,kind,a,b=e
            if not enabled[k]:verdict[k]='disabled'
            elif kind=='enable':verdict[k]='control'
            elif kind=='show':shown[a]=b;verdict[k]='applied'
            else:
                p=b
                while p!=ROOT and p!=a:p=parent[p]
                if p==a:verdict[k]='cycle'
                else:parent[a]=b;verdict[k]='applied'
        children={n:[] for n in self.names|{ROOT}}
        for n,p in parent.items():children[p].append(n)
        stack=sorted(children[ROOT],reverse=True);order=[]
        while stack:
            n=stack.pop()
            if shown[n]:
                order.append(n);stack.extend(sorted(children[n],reverse=True))
        return parent,shown,order,verdict,len(ready)

    def stats(self,revision):
        _,_,order,_,n=self._state(revision);count=len(self._version(revision))
        return {'observed':count,'ready':n,'pending':count-n,'visible':len(order)}

    def parent(self,revision,node):
        self._version(revision);_need(_node(node) in self.names)
        return self._state(revision)[0][node]

    def shown(self,revision,node):
        self._version(revision);_need(_node(node) in self.names)
        return self._state(revision)[1][node]

    def rank(self,revision,node):
        self._version(revision);_need(_node(node) in self.names)
        order=self._state(revision)[2]
        return order.index(node) if node in order else None

    def select(self,revision,index):
        order=self._state(revision)[2];_need(type(index) is int and 0<=index<len(order))
        return order[index]

    def slice(self,revision,start,stop):
        order=self._state(revision)[2]
        _need(type(start) is int and type(stop) is int and 0<=start<=stop<=len(order) and stop-start<=4096)
        return order[start:stop]

    def explain(self,revision,event):
        k=_key(event);ops=self._version(revision);_need(k in ops)
        return self._state(revision)[3][k]

    def export(self,revision):
        return [_wire(k,e) for k,e in sorted(self._version(revision).items())]

    def release(self,revision):
        self._version(revision);_need(revision!=0);del self.versions[revision]
