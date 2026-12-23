import json, struct, collections, math, os
os.chdir(os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-064'))
f=open('model.safetensors','rb'); n=struct.unpack('<Q',f.read(8))[0]
h=json.loads(f.read(n)); meta=h.pop('__metadata__',None)
rows=[]
for k,v in h.items():
    c=1
    for s in v['shape']: c*=s
    rows.append({'name':k,'dtype':v['dtype'],'shape':v['shape'],'numel':c,'offsets':v['data_offsets']})
rows.sort(key=lambda r:r['name'])
total=sum(r['numel'] for r in rows)
print('header_len',n,'metadata',meta)
print('tensors',len(rows),'total_numel',total,'claimed 100111872 diff',total-100111872)
print('dtypes',collections.Counter(r['dtype'] for r in rows))
print('file_size',os.path.getsize('model.safetensors'),'8+header+2*numel',8+n+2*total)
# pattern summary
import re
pat=collections.Counter()
for r in rows: pat[(re.sub(r'\.\d+\.','.N.',r['name']),r['dtype'],tuple(r['shape']))]+=1
for (nm,dt,sh),c in sorted(pat.items()): print(f"{c:3d} x {nm} {dt} {list(sh)} numel={math.prod(sh) if sh else 1}")
nonlayer=[r for r in rows if not re.search(r'\.\d+\.',r['name'])]
print('non-layer tensors:',[(r['name'],r['shape']) for r in nonlayer])
# theory from config
c=json.load(open('config.json')); L,d,H,KV,V,I=c['n_layer'],c['n_embd'],c['n_head'],c['n_kv_heads'],c['vocab_size'],c['intermediate_size']; hd=c['head_dim']
print(f"\nconfig L={L} d={d} H={H} KV={KV} hd={hd} V={V} I={I}")
emb=V*d
per={}
# inferred from census shapes; fill generically below in output analysis
q=d*H*hd; k=d*KV*hd; o=H*hd*d
per['attn q+k+v+o weights']=q+2*k+o
per['attn biases q,k,v,o']=H*hd+2*KV*hd+d
per['mlp gate+up+down']=3*d*I
per['mlp biases']=2*I+d
per['2x LayerNorm w+b']=4*d
for kk,vv in per.items(): print(kk,vv)
layer=sum(per.values()); print('per layer (with biases)',layer)
print('emb',emb,'final LN',2*d,'TOTAL theory',emb+L*layer+2*d)
print('theory no biases anywhere',emb+L*(q+2*k+o+3*d*I+2*d)+d)
print('embedding share %',100*emb/total)
json.dump({'header_len':n,'metadata':meta,'tensors':len(rows),'total_numel':total,'rows':rows},open('logs/census.json','w'),indent=1)
