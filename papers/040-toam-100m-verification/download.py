import urllib.request, hashlib, os, json
base="https://huggingface.co/ksg91/toam-100m-v0.2/resolve/main/"
files=["README.md","config.json","generation_config.json","model.safetensors","toam-100m-v0.2-f16.gguf","toam-100m-v0.2-q8_0.gguf","tiny_agent.py","tokenizer_config.json"]
meta={}
for f in files:
    if os.path.exists(f): 
        print("skip",f); continue
    print("downloading",f,flush=True)
    urllib.request.urlretrieve(base+f, f)
    h=hashlib.sha256()
    with open(f,'rb') as fh:
        for chunk in iter(lambda: fh.read(1<<20), b''): h.update(chunk)
    meta[f]={"bytes":os.path.getsize(f),"sha256":h.hexdigest()}
    print(f, meta[f],flush=True)
json.dump(meta, open("download-meta.json","w"), indent=2)
