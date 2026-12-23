import sys; sys.path=[p for p in sys.path if "dist-packages" not in p]
exec(open('~/workspace/goals/goal/hidden_files/audit-065/scripts/speed.py').read().split("res={}")[0])
for name in ['model.onnx','model_fp16.onnx']:
 so=ort.SessionOptions(); so.intra_op_num_threads=1; so.inter_op_num_threads=1; so.graph_optimization_level=ort.GraphOptimizationLevel.ORT_ENABLE_ALL
 s=ort.InferenceSession(f'{BASE}/model/onnx/{name}',so,providers=['CPUExecutionProvider']); rng=np.random.default_rng(7)
 for sec in [1.0,4.0]:
  x=rng.standard_normal((1,int(sec*16000))).astype(np.float32)
  for _ in range(3):s.run(None,{'input_values':x})
  ts=[]
  for _ in range(15):
   t0=time.perf_counter();s.run(None,{'input_values':x});ts.append((time.perf_counter()-t0)*1000)
  print(name,'1thread',sec,'p50',round(float(np.median(ts)),2),'p95',round(float(np.percentile(ts,95)),2),'minmax',round(float(np.min(ts)),2),round(float(np.max(ts)),2))
