import onnx, json, pathlib, collections
out = pathlib.Path(__file__).parent
result = {}
for name in ["model.onnx", "model_quantized.onnx"]:
    p = out / name
    if not p.exists():
        result[name] = {"missing": True}
        continue
    m = onnx.load(str(p), load_external_data=False)
    total = 0
    by_dtype = collections.Counter()
    by_elems = {}
    n_init = 0
    for init in m.graph.initializer:
        n = 1
        for d in init.dims:
            n *= d
        total += n
        by_dtype[str(init.data_type)] += n
        by_elems[init.name] = n
        n_init += 1
    top = sorted(by_elems.items(), key=lambda kv: -kv[1])[:15]
    result[name] = {
        "file_bytes": p.stat().st_size,
        "n_initializers": n_init,
        "total_elements": total,
        "by_dtype": {k: v for k, v in by_dtype.items()},
        "top15": top,
        "n_nodes": len(m.graph.node),
        "opset": [f"{o.domain or 'ai.onnx'}:{o.version}" for o in m.opset_import],
    }
    print(name, result[name]["file_bytes"], "elems", total, "inits", n_init, "nodes", result[name]["n_nodes"])
(out / "census-results.json").write_text(json.dumps(result, indent=1, ensure_ascii=False))
print("saved census-results.json")
