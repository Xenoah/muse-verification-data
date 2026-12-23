import sys; sys.path=[p for p in sys.path if "dist-packages" not in p]
import os,collections
import onnxruntime as ort
base=os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-065')
for name in ['model.onnx','model_fp16.onnx','model_quantized.onnx']:
    p=f'{base}/model/onnx/{name}'
    so=ort.SessionOptions(); so.intra_op_num_threads=1
    s=ort.InferenceSession(p,so,providers=['CPUExecutionProvider'])
    print(name,os.path.getsize(p),'bytes =',round(os.path.getsize(p)/1e6,4),'MB(decimal)',round(os.path.getsize(p)/1048576,2),'MiB')
    print(' inputs',[(i.name,i.type,i.shape) for i in s.get_inputs()],'outputs',[(o.name,o.type,o.shape) for o in s.get_outputs()])
    print(' providers',s.get_providers(),'meta',{k:v for k,v in s.get_modelmeta().custom_metadata_map.items()},
          s.get_modelmeta().producer_name,s.get_modelmeta().graph_name)
    del s
# operator census straight from the protobuf bytes (no onnx pkg): use ort's optimized dump
for name in ['model.onnx','model_fp16.onnx','model_quantized.onnx']:
    so=ort.SessionOptions(); so.intra_op_num_threads=1
    so.optimized_model_filepath=f'{base}/logs/opt_{name}'
    so.graph_optimization_level=ort.GraphOptimizationLevel.ORT_DISABLE_ALL
    s=ort.InferenceSession(f'{base}/model/onnx/{name}',so,providers=['CPUExecutionProvider']); del s
    raw=open(f'{base}/logs/opt_{name}','rb').read()
    ops=['MatMul','DynamicQuantizeLinear','MatMulInteger','DequantizeLinear','QuantizeLinear','Conv','Gemm','Cast','LayerNormalization','Erf','Softmax','Transpose','Gather','ConvInteger','QLinearConv','FusedConv','Attention','GroupNorm','InstanceNormalization','ReduceMean','Sqrt','Pow','Tanh','Sigmoid']
    print(name,'op-type string hits',{o:raw.count(b'\x00'+o.encode())+raw.count(bytes([len(o)])+o.encode()) for o in ops if raw.count(o.encode())})
