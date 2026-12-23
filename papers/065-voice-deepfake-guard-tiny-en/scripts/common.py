import os, json
import numpy as np
BASE=os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-065')
def load_wavs(n=800,sub='raw'):
    return [np.fromfile(f"{BASE}/data/{sub}/{i:04d}.f32",dtype=np.float32) for i in range(n)]
def clip(w,sec,mode='head'):
    L=int(sec*16000)
    c=w[:L] if mode=='head' else w[-L:]
    if len(c)<8000: c=np.pad(c,(0,8000-len(c)))
    return c.astype(np.float32)
def norm(x):  # Wav2Vec2FeatureExtractor do_normalize: zero mean, unit variance per clip
    x=x.astype(np.float32)
    return ((x-x.mean())/np.sqrt(x.var()+1e-7)).astype(np.float32)
def softmax(lg):
    z=lg-lg.max(-1,keepdims=True); e=np.exp(z); return e/e.sum(-1,keepdims=True)
def roc(y,p):
    o=np.argsort(-p); y=y[o]; p=p[o]
    P=y.sum(); N=len(y)-P
    tp=np.cumsum(y); fp=np.cumsum(1-y)
    keep=np.r_[p[1:]!=p[:-1],True]
    tpr=np.r_[0,tp[keep]/P]; fpr=np.r_[0,fp[keep]/N]
    return fpr,tpr
def eer(y,p):
    fpr,tpr=roc(y,p); fnr=1-tpr
    i=int(np.argmin(np.abs(fnr-fpr)))
    return float((fpr[i]+fnr[i])/2)
def auc(y,p):
    fpr,tpr=roc(y,p); return float((np.trapezoid if hasattr(np,'trapezoid') else np.trapz)(tpr,fpr))
def metrics(y_fake,p):
    pred=(p>=0.5).astype(int)
    fpr,tpr=roc(y_fake,p)
    def tpr_at(f):
        k=np.where(fpr<=f)[0]; return float(tpr[k.max()]) if len(k) else 0.0
    # threshold achieving given FPR on reals (empirical, this split)
    reals=np.sort(p[y_fake==0])[::-1]
    return dict(n=int(len(y_fake)),eer=round(eer(y_fake,p),5),auc=round(auc(y_fake,p),5),
        acc050=round(float((pred==y_fake).mean()),4),
        real_fpr050=round(float(pred[y_fake==0].mean()),4),
        fake_rec050=round(float(pred[y_fake==1].mean()),4),
        tpr_at_5fpr=round(tpr_at(0.05),4),tpr_at_1fpr=round(tpr_at(0.01),4),
        p_fake_real_med=round(float(np.median(p[y_fake==0])),4),
        p_fake_fake_med=round(float(np.median(p[y_fake==1])),4))
