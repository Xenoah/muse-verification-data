import json, sys
sys.path.insert(0, '~/workspace/research-002/llama.cpp/gguf-py')
import gguf

def census(path):
    r = gguf.GGUFReader(path)
    total = 0; tensors = []
    for t in r.tensors:
        n = int(t.n_elements); total += n
        tensors.append({"name": t.name, "type": str(t.tensor_type), "n": n,
                        "shape": [int(x) for x in t.shape]})
    meta = {}
    for name, f in r.fields.items():
        try:
            meta[name] = str(f.parts[-1])[:200]
        except Exception:
            pass
    return {"file": path, "total_elements": total, "n_tensors": len(tensors),
            "tensors": tensors, "meta": meta}

if __name__ == "__main__":
    print(json.dumps(census(sys.argv[1]), indent=1))
