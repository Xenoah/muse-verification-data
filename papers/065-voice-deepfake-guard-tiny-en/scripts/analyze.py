import sys,os,json
sys.path.insert(0,os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-065/scripts'))
import numpy as np
from common import *
meta=json.load(open(BASE+'/data/meta.json')); y=np.array([1 if m['label']==0 else 0 for m in meta]) # 1=fake
L=json.load(open(BASE+'/logs/logits.json'))
for k,v in L.items():
 lg=np.array(v); p=softmax(lg)[:,0]
 print(k,metrics(y,p))
 for th in [0.5,0.2296,0.6038,0.15,0.20,0.25]:
  pr=p>=th; print(' th',th,'realFPR',round(float(pr[y==0].mean()),4),'fakeRec',round(float(pr[y==1].mean()),4),'acc',round(float((pr.astype(int)==y).mean()),4))
 # calibrated p at .5 same argmax; calibration thresholds perhaps intended raw? print calibrated metrics threshold
 pc=softmax(lg/1.9555)[:,0]
 print(' calibrated th .2296/.6038',[(round(float((pc>=t)[y==0].mean()),4),round(float((pc>=t)[y==1].mean()),4)) for t in (.2296,.6038)])
if 'fp32_head4' in L and 'int8_head4' in L:
 a=np.array(L['fp32_head4']); b=np.array(L['int8_head4']); dp=np.abs(softmax(a)-softmax(b))
 print('PARITY full800 argmax',float((a.argmax(1)==b.argmax(1)).mean()),'flips',int((a.argmax(1)!=b.argmax(1)).sum()),'maxDp',float(dp.max()),'meanDp',float(dp.mean()),'median clip maxDp',float(np.median(dp.max(1))),'p95',float(np.percentile(dp.max(1),95)),'maxDlogit',float(np.abs(a-b).max()))
 idx=np.where(a.argmax(1)!=b.argmax(1))[0]
 print('flip idx/labels/fp32p/int8p',[(int(i),int(y[i]),round(float(softmax(a)[i,0]),4),round(float(softmax(b)[i,0]),4)) for i in idx])
 for lab in [0,1]: print(' dp label fake=',lab,'max',float(dp[y==lab].max()),'meanclip',float(dp[y==lab].max(1).mean()))
# confidence distributions and errors
p=softmax(np.array(L['fp32_head4']))[:,0]
for lab,name in [(0,'real'),(1,'fake')]:
 x=p[y==lab]; print(name,'p_fake quantiles',np.round(np.percentile(x,[0,5,25,50,75,95,100]),4).tolist(),'confident wrong/right counts p<.05',int((x<.05).sum()),'p>.95',int((x>.95).sum()))
# bootstrap CI deterministic
rng=np.random.default_rng(65); vals=[]
for _ in range(2000):
 i=np.r_[rng.choice(np.where(y==0)[0],400,True),rng.choice(np.where(y==1)[0],400,True)]
 vals.append((eer(y[i],p[i]),auc(y[i],p[i])))
vals=np.array(vals); print('bootstrap EER 95CI',np.percentile(vals[:,0],[2.5,50,97.5]),'AUC',np.percentile(vals[:,1],[2.5,50,97.5]))
