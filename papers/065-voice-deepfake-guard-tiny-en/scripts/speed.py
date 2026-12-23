import sys; sys.path=[p for p in sys.path if "dist-packages" not in p]
import os,time,json
import numpy as np, onnxruntime as ort
BASE=os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-065')
print('loadavg start',os.getloadavg())
res={}
for name in ['model.onnx','model_fp16.onnx','model_quantized.onnx']:
 for threads in ([4,1] if name=='model_quantized.onnx' else [4]):
  so=ort.SessionOptions(); so.intra_op_num_threads=threads; so.inter_op_num_threads=1; so.graph_optimization_level=ort.GraphOptimizationLevel.ORT_ENABLE_ALL
  t0=time.perf_counter(); s=ort.InferenceSession(f'{BASE}/model/onnx/{name}',so,providers=['CPUExecutionProvider']); load=time.perf_counter()-t0
  rng=np.random.default_rng(7)
  for sec in [1.0,2.0,4.0]:
   x=rng.standard_normal((1,int(sec*16000))).astype(np.float32)
   for _ in range(3): s.run(None,{'input_values':x})
   ts=[]
   for _ in range(15):
    t0=time.perf_counter(); s.run(None,{'input_values':x}); ts.append((time.perf_counter()-t0)*1000)
   res[f'{name}|t{threads}|{sec}']={'p50':round(float(np.median(ts)),2),'p95':round(float(np.percentile(ts,95)),2),'min':round(float(np.min(ts)),2),'max':round(float(np.max(ts)),2),'rtf':round(float(np.median(ts)/(sec*1000)),4),'times':[round(float(x),2) for x in ts]}
   print(name,'threads',threads,sec,res[f'{name}|t{threads}|{sec}'],'load_s',round(load,2),flush=True)
  del s
json.dump(res,open(BASE+'/logs/speed.json','w'),indent=1)
print('loadavg end',os.getloadavg())
