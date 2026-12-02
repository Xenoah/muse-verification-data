import json, numpy as np
from gguf import GGUFReader
r = GGUFReader("gemma-3-270m-it-Q8_0.gguf")
total = 0; emb = 0; per = []
for t in r.tensors:
    n = int(np.prod([int(x) for x in t.shape]))
    total += n
    if "token_embd" in t.name: emb += n
    per.append({"name": t.name, "shape": [int(x) for x in t.shape], "elements": n, "type": str(t.tensor_type)})
def field(name):
    f = r.get_field(name)
    return f.contents() if f is not None else None
out = {"total_elements": total, "token_embd_elements": emb, "non_embedding_elements": total - emb,
       "n_tensors": len(r.tensors), "context_length": field("gemma3.context_length"),
       "block_count": field("gemma3.block_count"), "embedding_length": field("gemma3.embedding_length")}
print(json.dumps(out, indent=1, ensure_ascii=False, default=str))
json.dump(per, open("gguf-tensors.json", "w"), indent=0)
for p in per:
    if "token_embd" in p["name"] or p["name"].startswith("output"): print(p)
