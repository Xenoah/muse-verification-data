import sys; sys.path=[p for p in sys.path if "dist-packages" not in p]
import os,json,time
sys.path.insert(0,os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-065/scripts'))
import numpy as np, onnxruntime as ort
from common import *
ref=json.load(open(BASE+'/logs/logits_torch32.json')); idx=ref['idx']; wavs=load_wavs()
for name in ['model.onnx','model_fp16.onnx','model_quantized.onnx']:
    so=ort.SessionOptions(); so.intra_op_num_threads=4; so.inter_op_num_threads=1
    s=ort.InferenceSession(f'{BASE}/model/onnx/{name}',so,providers=['CPUExecutionProvider'])
    for sec in (4.0,1.0):
        t0=time.time(); lg=[]
        for i in idx:
            x=norm(clip(wavs[i],sec))[None,:]
            lg.append(s.run(None,{'input_values':x})[0][0])
        lg=np.array(lg); el=time.time()-t0
        r=np.array(ref['logits'][str(sec)])
        dp=np.abs(softmax(lg)-softmax(r))
        print(f"{name} {sec}s n=32 {el:.2f}s ({el/32*1000:.1f} ms/clip) argmax {float((lg.argmax(1)==r.argmax(1)).mean()):.4f} "
              f"maxDp {dp.max():.6f} meanDp {dp.mean():.6f} maxDlogit {np.abs(lg-r).max():.5f}")
    del s
