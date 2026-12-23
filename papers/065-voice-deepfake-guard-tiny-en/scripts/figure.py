import sys,os,json
sys.path.insert(0,os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-065/scripts'))
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from common import *
font_manager.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams['font.family']='Noto Sans CJK JP'; plt.rcParams['axes.unicode_minus']=False
meta=json.load(open(BASE+'/data/meta.json')); y=np.array([1 if m['label']==0 else 0 for m in meta])
L=json.load(open(BASE+'/logs/logits.json')); P=json.load(open(BASE+'/logs/probe_logits.json'))
p=lambda a: softmax(np.array(a))[:,0]
fig,ax=plt.subplots(1,2,figsize=(11,4.6),gridspec_kw={'width_ratios':[1.05,1]})
series=[('先頭1秒',p(P['fp32_head1']),'#b0b0b0'),('先頭2秒',p(P['fp32_head2']),'#e0a458'),('先頭4秒（公式条件）',p(L['fp32_head4']),'#2864a0'),('末尾4秒',p(P['fp32_tail4']),'#3a9a6c')]
for name,q,c in series:
 f,t=roc(y,q); ax[0].plot(f*100,t*100,lw=2,color=c,label=f"{name}  AUC {auc(y,q):.3f}")
ax[0].plot([0,100],[0,100],'--',color='#999',lw=1)
q=p(L['fp32_head4']); ax[0].plot([0],[(q[y==1]>=.5).mean()*100],'o',ms=8,color='#c0392b')
ax[0].annotate('既定しきい値0.50\n検出6.5% / 誤報0%',xy=(0,6.5),xytext=(18,10),fontsize=10,color='#c0392b',arrowprops=dict(arrowstyle='->',color='#c0392b'))
ax[0].set(xlabel='本物の声を偽物と判定する割合 (%)',ylabel='合成音声を検出する割合 (%)',title='公開held-out 800件のROC',xlim=(-2,102),ylim=(-2,102))
ax[0].grid(alpha=.25); ax[0].legend(fontsize=9,loc='lower right')
labels=['clean','μ-law 8k\n300–3400Hz','Opus 12k','MP3 32k']; eers=[31.0,25.0,39.0,42.0]; rec=[9,18,7,7]; fpr=[0,0,3,2]
x=np.arange(4); w=.26
ax[1].bar(x-w,eers,w,label='EER',color='#2864a0'); ax[1].bar(x,rec,w,label='0.50での検出率',color='#3a9a6c'); ax[1].bar(x+w,fpr,w,label='0.50での誤報率',color='#c0392b')
for i,v in enumerate(eers): ax[1].text(i-w,v+1,f'{v:.0f}',ha='center',fontsize=9)
for i,v in enumerate(rec): ax[1].text(i,v+1,f'{v}',ha='center',fontsize=9)
ax[1].set_xticks(x,labels,fontsize=9); ax[1].set(ylabel='%',title='同じ200件を通話・圧縮コーデックへ通した後',ylim=(0,50))
ax[1].grid(axis='y',alpha=.25); ax[1].legend(fontsize=9)
fig.tight_layout(); fig.savefig(BASE+'/fig1-roc-codec.png',dpi=180)
print(BASE+'/fig1-roc-codec.png')
