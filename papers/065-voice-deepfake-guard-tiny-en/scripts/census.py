import json,struct,collections,os
base=os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-065')
p=base+'/model/model.safetensors'
with open(p,'rb') as f:
    n=struct.unpack('<Q',f.read(8))[0]; hdr=json.loads(f.read(n))
meta=hdr.pop('__metadata__',None)
tot=0; by=collections.Counter(); dts=collections.Counter()
for k,v in hdr.items():
    c=1
    for s in v['shape']: c*=s
    tot+=c; dts[v['dtype']]+=c
    parts=k.split('.')
    key='.'.join(parts[:2]) if parts[0]=='hubert' else parts[0]
    if k.startswith('hubert.encoder.layers.'): key='hubert.encoder.layers.'+parts[3]
    by[key]+=c
print('file bytes',os.path.getsize(p),'header',n,'meta',meta)
print('tensors',len(hdr),'elements',tot,'dtypes',dict(dts))
print('8+hdr+4*tot =',8+n+4*tot)
for k in sorted(by): print(f'{k:45} {by[k]:>12} {by[k]/tot*100:5.2f}%')
print()
for k in sorted(hdr):
    if 'encoder.layers.1.' in k: continue
    print(k,hdr[k]['shape'],hdr[k]['dtype'])
# theoretical
conv=[(512,1,10),(512,512,3),(512,512,3),(512,512,3),(512,512,3),(512,512,2),(512,512,2)]
print('conv weights theory',sum(a*b*c for a,b,c in conv))
