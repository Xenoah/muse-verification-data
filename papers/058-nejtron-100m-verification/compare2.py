import numpy as np, gguf
from safetensors import safe_open
r = gguf.GGUFReader('models/Nejtron-100M-Base-F16.gguf')
gt = {t.name: t for t in r.tensors}
def garr(name, shape):
    g = gt[name]
    a = np.array(g.data, dtype=np.float32)
    # gguf-py: data already in numpy shape = reversed ggml dims? print both
    return a
with safe_open('base-model/model.safetensors','pt') as f:
    for gname, sname in [("blk.0.attn_q.weight","model.layers.0.self_attn.q_proj.weight"),
                          ("blk.0.attn_k.weight","model.layers.0.self_attn.k_proj.weight"),
                          ("blk.5.attn_q.weight","model.layers.5.self_attn.q_proj.weight"),
                          ("blk.0.attn_output.weight","model.layers.0.self_attn.o_proj.weight")]:
        s = f.get_tensor(sname).numpy().astype(np.float32)
        a = garr(gname, s.shape)
        print(gname, "gguf data shape:", a.shape, "safetensors:", s.shape)
        for label, cand in [("asis", a), ("T", a.T if a.ndim==2 else a)]:
            if cand.shape==s.shape:
                d=np.abs(cand-s); print("  ", label, "max", d.max(), "mean", d.mean())
