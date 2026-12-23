import os,sys,json,time
os.environ['HF_HUB_OFFLINE']='1'; os.environ['TRANSFORMERS_OFFLINE']='1'
sys.path.insert(0,os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-065/scripts'))
import numpy as np, torch
from common import *
from transformers import AutoFeatureExtractor, AutoModelForAudioClassification
torch.set_num_threads(2)
fe=AutoFeatureExtractor.from_pretrained(BASE+'/model')
model=AutoModelForAudioClassification.from_pretrained(BASE+'/model').eval()
meta=json.load(open(BASE+'/data/meta.json')); wavs=load_wavs()
idx=list(range(0,800,25))[:32]
out={}
with torch.no_grad():
    for sec in (4.0,1.0):
        lg=[]; t0=time.time()
        for i in idx:
            c=clip(wavs[i],sec)
            enc=fe(c,sampling_rate=16000,return_tensors='pt')
            kw={'input_values':enc['input_values']}
            if enc.get('attention_mask') is not None: kw['attention_mask']=enc['attention_mask']
            lg.append(model(**kw).logits[0].numpy())
            if sec==4.0 and i==idx[0]:
                mine=norm(c); theirs=enc['input_values'][0].numpy()
                print('norm check max abs diff',float(np.abs(mine-theirs).max()),'len',len(mine),len(theirs),
                      'mask sum',int(enc['attention_mask'].sum()) if enc.get('attention_mask') is not None else None)
        out[str(sec)]=np.array(lg).tolist()
        print(f'torch bs1 {sec}s 32 clips {time.time()-t0:.1f}s',flush=True)
json.dump({'idx':idx,'logits':out},open(BASE+'/logs/logits_torch32.json','w'))
print('done')
