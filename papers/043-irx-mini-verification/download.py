import urllib.request, hashlib, os, json
url="https://huggingface.co/ikppramesh/irx-mini-GGUF/resolve/main/irx-mini-Q8_0.gguf"
fn="irx-mini-Q8_0.gguf"
if not os.path.exists(fn):
    urllib.request.urlretrieve(url, fn)
h=hashlib.sha256()
with open(fn,'rb') as fh:
    for chunk in iter(lambda: fh.read(1<<20), b''): h.update(chunk)
meta={"file":fn,"bytes":os.path.getsize(fn),"sha256":h.hexdigest()}
json.dump(meta, open("download-meta.json","w"), indent=2)
print(meta)
