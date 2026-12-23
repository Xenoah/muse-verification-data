import os,sys,json,time
os.environ['HF_HUB_OFFLINE']='1'; os.environ['TRANSFORMERS_OFFLINE']='1'
import numpy as np, torch
from transformers import AutoFeatureExtractor, AutoModelForAudioClassification
base=os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-065')
torch.set_num_threads(4)
print('torch',torch.__version__,'threads',torch.get_num_threads())
t0=time.time()
fe=AutoFeatureExtractor.from_pretrained(base+'/model')
model=AutoModelForAudioClassification.from_pretrained(base+'/model').eval()
print('load sec',round(time.time()-t0,2),'params',sum(p.numel() for p in model.parameters()),
      'buffers',sum(b.numel() for b in model.buffers()),'id2label',model.config.id2label,
      'layer_weights',model.layer_weights.detach().numpy().tolist() if hasattr(model,'layer_weights') else None)
meta=json.load(open(base+'/data/meta.json'))
wavs=[np.fromfile(f"{base}/data/raw/{i:04d}.f32",dtype=np.float32) for i in range(800)]
def score(sec,mode='head'):
    L=int(sec*16000); clips=[]
    for w in wavs:
        c=w[:L] if mode=='head' else w[-L:]
        if len(c)<8000: c=np.pad(c,(0,8000-len(c)))
        clips.append(c.astype(np.float32))
    out=[]
    with torch.no_grad():
        for i in range(0,800,16):
            enc=fe(clips[i:i+16],sampling_rate=16000,padding=True,truncation=True,max_length=L,return_tensors='pt')
            kw={'input_values':enc['input_values']}
            if enc.get('attention_mask') is not None: kw['attention_mask']=enc['attention_mask']
            out.append(model(**kw).logits.numpy())
    return np.concatenate(out)
res={}
for sec,mode in [(4.0,'head'),(1.0,'head'),(2.0,'head'),(4.0,'tail'),(7.0,'head')]:
    t0=time.time(); lg=score(sec,mode); el=time.time()-t0
    res[f'{mode}{sec}']=lg.tolist()
    print(f'{mode} {sec}s 800 clips {el:.1f}s  {el/800*1000:.1f} ms/clip batched16',flush=True)
json.dump(res,open(base+'/logs/logits_torch.json','w'))
print('peak RSS MB',round(__import__('resource').getrusage(__import__('resource').RUSAGE_SELF).ru_maxrss/1024))
