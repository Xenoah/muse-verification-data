import numpy as np, torch, gguf
from safetensors import safe_open
r = gguf.GGUFReader('models/Nejtron-100M-Base-F16.gguf')
gt = {t.name: t for t in r.tensors}
print("gguf tensors:", len(gt))
# mapping: gguf token_embd.weight -> model.embed_tokens.weight ; blk.N.attn_q.weight -> model.layers.N.self_attn.q_proj.weight etc.
pairs = [
 ("token_embd.weight", "model.embed_tokens.weight"),
 ("blk.0.attn_q.weight", "model.layers.0.self_attn.q_proj.weight"),
 ("blk.0.ffn_down.weight", "model.layers.0.mlp.down_proj.weight"),
 ("blk.13.attn_v.weight", "model.layers.13.self_attn.v_proj.weight"),
 ("output_norm.weight", "model.norm.weight"),
]
with safe_open('base-model/model.safetensors','pt') as f:
    for gname, sname in pairs:
        g = gt[gname]
        garr = np.array(g.data, dtype=np.float32)  # gguf-py returns dequantized? for F16 data is float16 array reshaped reversed dims
        s = f.get_tensor(sname).numpy().astype(np.float32)
        # gguf shape is reversed (ne order); transpose comparison
        if garr.shape != s.shape:
            garr = garr.reshape(s.shape) if garr.size==s.size else garr
            # try transpose for 2D
            if len(s.shape)==2:
                garr = np.array(g.data, dtype=np.float32).reshape(s.shape[::-1]).T
        diff = np.abs(garr - s)
        print(gname, "shape", s.shape, "max|diff|", diff.max(), "mean|diff|", diff.mean(), "safetensors std", s.std())
