"""Targeted independent contract audit. No private release files are modified."""
import argparse, json, sys
from pathlib import Path
from collections import Counter

parser=argparse.ArgumentParser()
parser.add_argument("--snapshot",required=True,type=Path)
args=parser.parse_args()
sys.path.insert(0,str(args.snapshot.resolve()))
from anytree import PreOrderIter, PostOrderIter, RenderTree, AsciiStyle, find, findall, find_by_attr, findall_by_attr

class Lazy:
    def __init__(self,name,children=()):
        self.name=name
        self.children=children

def get_tree():
    # Independently specified fixture, including an empty middle branch.
    return Lazy("r", (Lazy("a",(Lazy("a1"),Lazy("a2"))),Lazy("b"),Lazy("c",(Lazy("c1"),))))

def events_case(cls):
    events=[]
    def events_children(name, names):
        for value in names:
            events.append(("read",name,value.name))
            yield value
    first=Lazy("first",events_children("first",[Lazy("f1"),Lazy("f2")]))
    pruned=Lazy("pruned")
    class Forbidden:
        def __iter__(self):
            raise AssertionError("Pruned branch was opened")
    pruned.children=Forbidden()
    last=Lazy("last")
    root=Lazy("root",events_children("root",[first,pruned,last]))
    stops=[]
    def stop(node):
        stops.append(node.name)
        return node is pruned
    value=[n.name for n in cls(root,stop=stop,filter_=lambda n:n is not first)]
    expected=["root","f1","f2","last"] if cls is PreOrderIter else ["f1","f2","last","root"]
    assert value==expected,(value,expected)
    assert Counter(stops)==Counter(["root","first","f1","f2","pruned","last"]),stops
    return {"output":value,"read_events":events,"stop_events":stops}

def renderer_custom():
    # A custom wrapper has a deliberate observable call; it must not be bypassed.
    calls=[]
    def wrapping_list(children):
        values=list(children)
        calls.append([n.name for n in values])
        return values
    rows=list(RenderTree(get_tree(),style=AsciiStyle(),childiter=wrapping_list))
    assert [r.node.name for r in rows]==["r","a","a1","a2","b","c","c1"]
    assert calls==[["a","b","c"],["a1","a2"],["c1"]],calls
    return {"custom_wrapper_calls":calls}

def render_builtin_default():
    result={}
    for mode in ("default","explicit_builtin_list","wrapper_list","sorted"):
        reads=[]
        def stream():
            for i in range(12):
                reads.append(i)
                yield Lazy(str(i))
        options={} if mode=="default" else {"childiter":list if mode=="explicit_builtin_list" else ((lambda x:list(x)) if mode=="wrapper_list" else (lambda x:sorted(x,key=lambda n:n.name)))}
        walk=iter(RenderTree(Lazy("root",stream()),**options))
        next(walk)
        assert reads==[],(mode,reads)
        next(walk)
        result[mode]=len(reads)
    assert result=={"default":2,"explicit_builtin_list":2,"wrapper_list":12,"sorted":12},result
    return result

def exception_path(kind, cls):
    failure=LookupError("sentinel")
    if kind=="children_iter":
        class Failing:
            def __iter__(self):
                raise failure
        root=Lazy("root",Failing())
        kwargs={}
    elif kind=="children_next":
        def stream():
            yield Lazy("first")
            raise failure
        root=Lazy("root",stream())
        kwargs={}
    else:
        root=get_tree()
        def callback(node):
            if node.name=="a1":raise failure
            return False if kind=="stop" else True
        kwargs={kind:callback}
    try:
        list(cls(root,**kwargs))
    except LookupError as e:
        assert e is failure
        return {"exception_identity_preserved":True}
    raise AssertionError("Expected an exception")

def search_wrappers():
    def tree():return Lazy("r",(Lazy("wanted"),Lazy("x",(Lazy("wanted"),))))
    assert [x.name for x in findall(tree(),lambda x:x.name=="wanted")]==["wanted","wanted"]
    assert [x.name for x in findall_by_attr(tree(),"wanted")]==["wanted","wanted"]
    assert find(tree(),lambda x:x.name=="x").name=="x"
    assert find_by_attr(tree(),"x").name=="x"
    assert find(tree(),lambda x:x.name=="absent") is None
    return {"four_search_entry_points":True}

cases=[]
for cls in (PreOrderIter,PostOrderIter):
    cases.append(("stream_events_"+cls.__name__,lambda cls=cls:events_case(cls)))
for cls in (PreOrderIter,PostOrderIter,RenderTree):
    for kind in ("children_iter","children_next"):
        cases.append((kind+"_"+cls.__name__,lambda kind=kind,cls=cls:exception_path(kind,cls)))
for cls in (PreOrderIter,PostOrderIter):
    for kind in ("filter_","stop"):
        cases.append((kind+"_exception_"+cls.__name__,lambda kind=kind,cls=cls:exception_path(kind,cls)))
cases.extend([("renderer_custom_transform",renderer_custom),("render_materialization_boundary",render_builtin_default),("search_wrappers",search_wrappers)])
records=[]
for name,fn in cases:
    try:records.append({"id":name,"pass":True,"detail":fn()})
    except Exception as e:records.append({"id":name,"pass":False,"error":type(e).__name__+": "+str(e)})
print(json.dumps({"snapshot":str(args.snapshot),"cases":records,"pass":all(r["pass"] for r in records)},indent=2))
sys.exit(0 if all(r["pass"] for r in records) else 1)
