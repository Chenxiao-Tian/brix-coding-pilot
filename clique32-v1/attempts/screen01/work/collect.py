import json,glob,os
b=open("/task/graph.bin","rb").read();best=[];source=None
for p in glob.glob("/work/answer*.json"):
 try:
  o=json.load(open(p));c=o["vertices"];base=o.get("index_base",0);c=[v-base for v in c]
  ok=len(c)==len(set(c)) and all(isinstance(v,int) and 0<=v<16384 for v in c) and all((b[u*2048+v//8]>>(v%8))&1 for i,u in enumerate(c) for v in c[i+1:])
  if ok and len(c)>len(best):best=c;source=p
 except Exception:pass
json.dump({"vertices":best,"index_base":0},open("/work/answer.json","w"))
json.dump({"best_size":len(best),"is_clique":True,"source":source,"qualifying":len(best)>=32},open("/work/result.json","w"),indent=2)
print("BEST VERIFIED",len(best),source,best)
