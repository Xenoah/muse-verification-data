import json,os,sys
import numpy as np
# TQ1_0: 54-byte block = qs[48]+qh[4]+fp16 scale, 256 trits.
# qs bytes carry 5 trits each (48*5=240), qh bytes 4 each (16). trit n of byte b: q=(b*3**n)&0xff; ((q*3)>>8)-1
POW3=[1,3,9,27,81]
TABLE=np.array([[((( (b*POW3[n])&0xff)*3)>>8)-1 for n in range(5)] for b in range(256)],dtype=np.int8)
def counts_for(byte_counts,ntrits):
    # byte_counts[256] -> trit counts for -1,0,1
    out=np.zeros(3,dtype=np.int64)
    for n in range(ntrits):
        for i,v in enumerate((-1,0,1)):
            out[i]+=int(byte_counts[TABLE[:,n]==v].sum())
    return out
d=json.load(open('~/workspace/goals/goal/hidden_files/audit-063/census.json'))
ts=sorted(d['tensors'],key=lambda x:x['offset'])
data_start=6163839520-(ts[-1]['offset']+5120*4)
path='~/workspace/goals/goal/hidden_files/audit-063/loyal-6gb.gguf'
size=os.path.getsize(path)
f=open(path,'rb'); tot=np.zeros(3,dtype=np.int64); blocks=0; bad=0; checked=0; smin=1e9; smax=0
per={}; zero_hist={}
for t in ts:
    if t['type']!='TQ1_0': continue
    nbytes=int(t['elems']*54/256); start=data_start+t['offset']
    if start+nbytes>size: continue
    f.seek(start); data=np.frombuffer(f.read(nbytes),dtype=np.uint8).reshape(-1,54)
    blocks+=len(data); checked+=1
    scales=data[:,52:54].copy().view('<f2').ravel().astype(np.float32)
    bad+=int((~np.isfinite(scales)|(scales<=0)).sum()); smin=min(smin,float(scales.min())); smax=max(smax,float(scales.max()))
    c=counts_for(np.bincount(data[:,:48].ravel(),minlength=256),5)+counts_for(np.bincount(data[:,48:52].ravel(),minlength=256),4)
    tot+=c
    tr=np.concatenate([TABLE[data[:,:48]].reshape(len(data),-1),TABLE[data[:,48:52]][:,:,:4].reshape(len(data),-1)],axis=1)
    z=(tr==0).sum(1); u,cn=np.unique(z,return_counts=True)
    for a,b in zip(u.tolist(),cn.tolist()): zero_hist[int(a)]=zero_hist.get(int(a),0)+int(b)
    del tr
    if t['name'] in ('blk.0.ffn_gate.weight','blk.31.ffn_gate.weight','blk.63.ffn_gate.weight'):
        per[t['name']]={"elems":t['elems'],"zero_pct":round(float(c[1]/c.sum()*100),3)}
total=int(tot.sum())
res={"file_bytes_at_run":size,"tq_tensors_checked":checked,"blocks":blocks,"bad_scales":bad,"scale_min":smin,"scale_max":smax,
 "trit_counts":{"-1":int(tot[0]),"0":int(tot[1]),"1":int(tot[2])},"total_trits":total,
 "trit_pct":{"-1":round(float(tot[0]/total*100),3),"0":round(float(tot[1]/total*100),3),"1":round(float(tot[2]/total*100),3)},
 "sample_tensors":per,"zeros_per_block_hist":{str(k):v for k,v in sorted(zero_hist.items())}}
print(json.dumps(res,ensure_ascii=False,indent=1))
json.dump(res,open('~/workspace/goals/goal/hidden_files/audit-063/trits.json','w'),ensure_ascii=False,indent=1)
