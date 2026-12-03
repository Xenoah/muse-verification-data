import json, collections
import numpy as np, onnx
m=onnx.load("tiny-int8/model_quantized.onnx", load_external_data=False)
g=m.graph
nodes=collections.Counter(n.op_type for n in g.node)
init_elems=0; dtype_elems=collections.Counter(); init_bytes=0
for t in g.initializer:
    n=int(np.prod(t.dims)) if t.dims else 1
    init_elems+=n; dtype_elems[str(t.data_type)]+=n
# data_type: 1=float32, 3=int8, 10=float16
elem_size={1:4,3:1,10:2,7:8,6:4,2:1,9:1}
for t in g.initializer:
    n=int(np.prod(t.dims)) if t.dims else 1
    init_bytes+=n*elem_size.get(t.data_type,4)
out={"nodes":dict(nodes),"num_nodes":len(g.node),"initializer_total_elements":init_elems,
 "elements_by_dtype":{k:int(v) for k,v in dtype_elems.items()},"initializer_bytes_est":init_bytes,
 "inputs":[i.name for i in g.input][:6],"outputs":[o.name for o in g.output]}
json.dump(out, open("onnx-graph.json","w"), indent=1)
print(json.dumps(out,indent=1))
