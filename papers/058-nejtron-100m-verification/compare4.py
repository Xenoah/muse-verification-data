import numpy as np, gguf
from safetensors import safe_open
r = gguf.GGUFReader('models/Nejtron-100M-Base-F16.gguf')
gt = {t.name: t for t in r.tensors}
def interleave(w):  # within head_dim=64: even positions from first half, odd from second half
    x = w.reshape(12, 64, 768)
    out = np.empty_like(x)
    out[:, 0::2] = x[:, :32]
    out[:, 1::2] = x[:, 32:]
    return out.reshape(768, 768)
def deinterleave(w):
    x = w.reshape(12, 64, 768)
    out = np.empty_like(x)
    out[:, :32] = x[:, 0::2]
    out[:, 32:] = x[:, 1::2]
    return out.reshape(768, 768)
with safe_open('base-model/model.safetensors','pt') as f:
    for layer in [0, 5, 13]:
        for proj, sname in [("attn_q","q_proj"), ("attn_k","k_proj")]:
            s = f.get_tensor(f"model.layers.{layer}.self_attn.{sname}.weight").numpy().astype(np.float32)
            g = np.array(gt[f"blk.{layer}.{proj}.weight"].data, dtype=np.float32)
            for name, cand in [("interleave(s)", interleave(s)), ("deinterleave(s)", deinterleave(s))]:
                d = np.abs(cand-g)
                print(f"layer{layer} {proj} {name}: max {d.max():.6f} mean {d.mean():.8f}")
