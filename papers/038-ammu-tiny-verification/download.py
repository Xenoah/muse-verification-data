from huggingface_hub import hf_hub_download
import os, hashlib, json
repo="kalyan-ks/Ammu-1.0-FactCheck-Need-tiny-ONNX-INT8"
files={}
for fn in ["model_quantized.onnx","config.json","tokenizer.json","tokenizer_config.json","special_tokens_map.json","README.md"]:
    p=hf_hub_download(repo_id=repo, filename=fn, local_dir="tiny-int8")
    data=open(p,'rb').read()
    files[fn]={"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
    print(fn, len(data), files[fn]["sha256"][:16])
json.dump(files, open("tiny-int8-files.json","w"), indent=1)
print(open("tiny-int8/config.json").read())
