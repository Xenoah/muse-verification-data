import numpy as np, gguf
from safetensors import safe_open
r = gguf.GGUFReader('models/Nejtron-100M-Base-F16.gguf')
gt = {t.name: t for t in r.tensors}
with safe_open('base-model/model.safetensors','pt') as f:
    s = f.get_tensor("model.layers.0.self_attn.q_proj.weight").numpy().astype(np.float32)
    g = np.array(gt["blk.0.attn_q.weight"].data, dtype=np.float32)
    # Is g a row permutation of s? compare sorted row checksums
    srows = np.sort(s.sum(axis=1)); grows = np.sort(g.sum(axis=1))
    print("row-sum multiset max diff:", np.abs(srows-grows).max())
    # llama.cpp permute: view as (12 heads, 2, 32, 768) swap the two halves within each head
    def permute(w):
        return w.reshape(12, 2, 32, 768)[:, ::-1].reshape(768, 768) if False else w.reshape(12,2,32,768).transpose(0,2,1,3).reshape(768,768)
    # standard convert_hf_to_gguf permute for q/k: reshape (n_head, head_dim//2, 2, hidden) -> transpose
    def permute2(w):
        return w.reshape(12, 32, 2, 768)[:, :, ::-1].reshape(768,768)
    def permute3(w):  # apply ggml-style: (n_head, 2, half, :) -> swap
        x = w.reshape(12, 2, 32, 768)
        return np.concatenate([x[:,1], x[:,0]], axis=1).reshape(768,768)
    for name, cand in [("permute-neox-halfswap-rows", permute3(s)), ("permute-interleave", permute2(s))]:
        d = np.abs(cand - g)
        print(name, "max", d.max(), "mean", d.mean())
    # also try inverse direction: permute g and compare to s
    for name, cand in [("g-halfswap", permute3(g)), ("g-interleave", permute2(g))]:
        d = np.abs(cand - s)
        print(name, "max", d.max(), "mean", d.mean())
