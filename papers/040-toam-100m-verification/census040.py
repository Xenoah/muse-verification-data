import struct, json
from collections import Counter
with open("model.safetensors","rb") as f:
    n=struct.unpack("<Q", f.read(8))[0]
    header=json.loads(f.read(n))
meta=header.pop("__metadata__", {})
total=0; by_dtype=Counter(); tensors={}
for name, info in header.items():
    shape=info["shape"]; cnt=1
    for x in shape: cnt*=x
    tensors[name]={"shape":shape,"dtype":info["dtype"],"elements":cnt}
    total+=cnt; by_dtype[info["dtype"]]+=cnt
emb=tensors["model.embed_tokens.weight"]["elements"]
print("metadata", meta)
print("tensor count", len(tensors))
print("total elements", total)
print("by dtype", dict(by_dtype))
print("embed (tied)", emb, emb/total*100)
# analytic from config: vocab 32768*768 + 12 layers...
import json as j
cfg=j.load(open("config.json"))
V,H,L,I=cfg["vocab_size"],cfg["hidden_size"],cfg["num_hidden_layers"],cfg["intermediate_size"]
heads, kv, hd = cfg["num_attention_heads"], cfg["num_key_value_heads"], cfg["head_dim"]
per_layer = H*heads*hd + H*kv*hd*2 + H*H + I*H*2 + H*I + 2*H  # q,k,v,o + gate,up,down + 2 norms (approx: q=H*heads*hd etc, o=heads*hd*H)
analytic = V*H + L*per_layer + H
print("analytic total (tied, +final norm)", analytic, "per_layer", per_layer)
json.dump({"total":total,"by_dtype":dict(by_dtype),"embed":emb,"tensors":tensors,"analytic":analytic}, open("census-results.json","w"), indent=2)
