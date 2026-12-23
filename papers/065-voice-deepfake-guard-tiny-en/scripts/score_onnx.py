import sys; sys.path=[p for p in sys.path if "dist-packages" not in p]
import os,json,time
sys.path.insert(0,os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-065/scripts'))
import numpy as np, onnxruntime as ort
from common import *
wavs=load_wavs()
def run(name,sec,mode='head',src=None,idx=None,threads=4):
    so=ort.SessionOptions(); so.intra_op_num_threads=threads; so.inter_op_num_threads=1
    s=ort.InferenceSession(f'{BASE}/model/onnx/{name}',so,providers=['CPUExecutionProvider'])
    W=src if src is not None else wavs
    I=idx if idx is not None else range(len(W))
    t0=time.time(); out=[]
    for i in I:
        out.append(s.run(None,{'input_values':norm(clip(W[i],sec,mode))[None,:]})[0][0])
    print(f'{name} {mode} {sec}s n={len(out)} {time.time()-t0:.1f}s',flush=True)
    del s; return np.array(out)
if __name__=='__main__':
    jobs=json.loads(sys.argv[1])
    path=BASE+'/logs/logits.json'
    res=json.load(open(path)) if os.path.exists(path) else {}
    for key,name,sec,mode in jobs:
        if key in res: print('skip',key); continue
        res[key]=run(name,sec,mode).tolist()
        json.dump(res,open(path,'w'))
    print('keys',list(res))
