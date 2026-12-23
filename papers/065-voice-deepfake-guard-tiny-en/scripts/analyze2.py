import sys,os,json
sys.path.insert(0,os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-065/scripts'))
import numpy as np
from common import *
meta=json.load(open(BASE+'/data/meta.json')); y=np.array([1 if m['label']==0 else 0 for m in meta])
L=json.load(open(BASE+'/logs/logits.json')); P=json.load(open(BASE+'/logs/probe_logits.json')); idx=P['subset_idx']
p=lambda a: softmax(np.array(a))[:,0]
clean=p(L['fp32_head4'])
print('subset clean',metrics(y[idx],clean[idx]))
for c in ['mulaw_8k','opus_12k','mp3_32k']:
 q=p(P['codec_'+c]); print(c,'metrics',metrics(y[idx],q),'score shift med real/fake',round(float(np.median(q[y[idx]==0]-clean[idx][y[idx]==0])),4),round(float(np.median(q[y[idx]==1]-clean[idx][y[idx]==1])),4),'argmax flips vs clean',int(((q>=.5)!=(clean[idx]>=.5)).sum()))
# windows score correlations / alarms
for k in ['fp32_head1','fp32_head2','fp32_tail4']:
 q=p(P[k]); print(k,'corr logitdiff with head4',round(float(np.corrcoef(np.log(q/(1-q)),np.log(clean/(1-clean)))[0,1]),3),'alarm overlap fake',int(((q>=.5)&(clean>=.5)&(y==1)).sum()),'q fake alarms',int(((q>=.5)&(y==1)).sum()))
# audio stats
wavs=load_wavs()
def stats(ws):
 rms=np.array([np.sqrt(np.mean(w*w)) for w in ws]); peak=np.array([np.max(np.abs(w)) for w in ws])
 def seg(a,b): return np.array([np.sqrt(np.mean(w[int(a*16000):int(b*16000)]**2)) if len(w)>a*16000 else np.nan for w in ws])
 def sil(w): # initial time until abs exceeds .01
  z=np.where(np.abs(w)>.01)[0]; return (z[0]/16000 if len(z) else len(w)/16000)
 def tsil(w):
  z=np.where(np.abs(w)>.01)[0]; return ((len(w)-1-z[-1])/16000 if len(z) else len(w)/16000)
 return dict(rms_med=round(float(np.median(rms)),4),peak_med=round(float(np.median(peak)),4),
  rms_0_05=round(float(np.nanmedian(seg(0,.5))),4),rms_05_1=round(float(np.nanmedian(seg(.5,1))),4),rms_3_4=round(float(np.nanmedian(seg(3,4))),4),
  init_low_med=round(float(np.median([sil(w) for w in ws])),3),tail_low_med=round(float(np.median([tsil(w) for w in ws])),3),
  dur_med=round(float(np.median([len(w)/16000 for w in ws])),3))
print('real audio',stats([w for w,m in zip(wavs,y) if m==0])); print('fake audio',stats([w for w,m in zip(wavs,y) if m==1]))
# duration subgroups head4 (clips >=4 vs <4) and tail
d=np.array([len(w)/16000 for w in wavs])
for name,m in [('>=4s',d>=4),('<4s',d<4)]:
 print(name,int(m.sum()),'real/fake',int((m&(y==0)).sum()),int((m&(y==1)).sum()),'head',metrics(y[m],clean[m]),'tail',metrics(y[m],p(P['fp32_tail4'])[m]))
# calibration ECE / Brier / NLL raw and temp
lg=np.array(L['fp32_head4'])
for T in [1,1.9555]:
 q=softmax(lg/T)[:,0]; bins=np.linspace(0,1,16); ece=0
 for i in range(15):
  m=(q>=bins[i])&(q<bins[i+1] if i<14 else q<=bins[i+1])
  if m.any(): ece+=m.mean()*abs(y[m].mean()-q[m].mean())
 print('T',T,'ECE15',round(float(ece),4),'Brier fake',round(float(np.mean((q-y)**2)),4),'NLL',round(float(-np.mean(y*np.log(np.clip(q,1e-12,1))+(1-y)*np.log(np.clip(1-q,1e-12,1)))),4),'mean p',round(float(q.mean()),4),'prevalence',.5)
# optimal threshold Youden / EER threshold approx
ths=np.unique(clean); best=max(((float((clean[y==1]>=t).mean()-(clean[y==0]>=t).mean()),t) for t in ths))
print('Youden J/threshold',best,'FPR/TPR',float((clean[y==0]>=best[1]).mean()),float((clean[y==1]>=best[1]).mean()))
for target in [.01,.05,.10,.20]:
 t=np.quantile(clean[y==0],1-target,method='higher'); print('empirical FPR target',target,'thr',round(float(t),6),'actual FPR',round(float((clean[y==0]>=t).mean()),4),'TPR',round(float((clean[y==1]>=t).mean()),4))
# gain parity
base=np.array(L['fp32_head4'])[idx[:32]]
for g in ['gain0.01','gain10.0']:
 q=np.array(P[g]); print(g,'max logit diff',float(np.abs(q-base).max()))
# splice baseline pairs
reals=[i for i in idx if y[i]==0]; fakes=[i for i in idx if y[i]==1]
print('splice source p med real/fake',float(np.median(clean[reals])),float(np.median(clean[fakes])),'fake alarm',float((clean[fakes]>=.5).mean()))
# FP16 subset? parity 32 from torch ref already; unnorm
for sec in ['4.0','1.0']:
 a=np.array(P[f'unnorm_fp32_{sec}'])
 for n in ['int8','fp16']:
  q=np.array(P[f'unnorm_{n}_{sec}']); print('unnorm',sec,n,'maxDp',float(np.abs(softmax(a)-softmax(q)).max()))
