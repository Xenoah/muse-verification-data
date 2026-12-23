import sys,os,json,struct
sys.path.insert(0,os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-065/scripts'))
import numpy as np
from common import *
meta=json.load(open(BASE+'/data/meta.json')); y=np.array([1 if m['label']==0 else 0 for m in meta])
L=json.load(open(BASE+'/logs/logits.json')); P=json.load(open(BASE+'/logs/probe_logits.json')); idx=P['subset_idx']
p=lambda a: softmax(np.array(a))[:,0]
checks=[]
def ck(name,got,want,tol=1e-9):
 ok=abs(float(got)-float(want))<=tol; checks.append(ok); print(('OK ' if ok else 'NG '),name,got,'vs draft',want)
q=p(L['fp32_head4']); m=metrics(y,q)
ck('EER',m['eer'],.315); ck('AUC',m['auc'],.77254,1e-5); ck('detect count',(q[y==1]>=.5).sum(),26); ck('FPR count',(q[y==0]>=.5).sum(),0)
for t,w in [(.15,.1625),(.20,.1425),(.25,.1175)]: ck(f'rec {t}',(q[y==1]>=t).mean(),w)
pc=softmax(np.array(L['fp32_head4'])/1.9555)[:,0]; ck('cal rec',(pc[y==1]>=.2296).mean(),.2125); ck('cal fpr',(pc[y==0]>=.2296).mean(),.02)
for k,e,a in [('fp32_head1',.44,.58147),('fp32_head2',.39,.65594),('fp32_tail4',.2675,.82449)]:
 mm=metrics(y,p(P[k])); ck(k+' EER',mm['eer'],e); ck(k+' AUC',mm['auc'],a,1e-5)
for c,e,a,r,f in [('mulaw_8k',.25,.7987,.18,0),('opus_12k',.39,.6321,.07,.03),('mp3_32k',.42,.6159,.07,.02)]:
 mm=metrics(y[idx],p(P['codec_'+c])); ck(c+' EER',mm['eer'],e); ck(c+' AUC',mm['auc'],a,1e-4); ck(c+' rec',mm['fake_rec050'],r); ck(c+' fpr',mm['real_fpr050'],f)
a=np.array(L['fp32_head4']); b=np.array(L['int8_head4'])
ck('parity flips',(a.argmax(1)!=b.argmax(1)).sum(),4); ck('maxDp',np.abs(softmax(a)-softmax(b)).max(),.12206637,1e-7); ck('ratio',np.abs(softmax(a)-softmax(b)).max()/.00352,34.68,.01)
for f in [.25,.5,.75]: print('splice',f,int((p(P[f'splice_fake{f}'])>=.5).sum()))
print('edges',dict(zip(P['edge_names'],np.round(p(P['edges']),3))))
print('transformer share',(7087872*2)/23689349,'int8 speed gain',1-68.69/78.46,'official',1-22.73/25.78,'realtime',1000/68.69,'int8/fp16 size',50634768/47447703-1)
print('all checks',all(checks),len(checks))
paper=open(os.path.expanduser('~/workspace/goals/goal/hidden_files/paper-065-voice-deepfake-guard-tiny-en-verification.md')).read()
print('chars',len(paper),'title chars',len(paper.splitlines()[0][2:]))
