import json, urllib.request
repos=["kalyan-ks/Ammu-1.0-FactCheck-Need-tiny-ONNX-INT8","kalyan-ks/Ammu-1.0-FactCheck-Need-tiny","kalyan-ks/Ammu-1.0-FactCheck-Need-base-ONNX-INT8"]
out={}
for r in repos:
    with urllib.request.urlopen(f"https://huggingface.co/api/models/{r}?blobs=true") as f:
        d=json.load(f)
    files=[{"path":s["rfilename"],"size":s.get("size"),"lfs_sha256":(s.get("lfs") or {}).get("oid")} for s in d.get("siblings",[])]
    out[r]={"id":d["id"],"sha":d.get("sha"),"downloads":d.get("downloads"),"files":files,"cardData":d.get("cardData")}
    print(r, d.get("sha"))
    for fi in files: print(" ", fi)
json.dump(out, open("hf-api-meta.json","w"), indent=1, ensure_ascii=False)
