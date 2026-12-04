import urllib.request, pathlib, hashlib, json, time
out=pathlib.Path('.')
def dl(url, name):
    p=out/name
    if p.exists() and p.stat().st_size>0:
        print('exists', name, p.stat().st_size); return
    req=urllib.request.Request(url, headers={'User-Agent':'muse-research'})
    t=time.time()
    with urllib.request.urlopen(req, timeout=300) as r, open(p,'wb') as f:
        while True:
            b=r.read(1<<20)
            if not b: break
            f.write(b)
    print('dl', name, p.stat().st_size, round(time.time()-t,1),'s')
dl('https://huggingface.co/hexgrad/Kokoro-82M/resolve/main/kokoro-v1_0.pth','kokoro-v1_0.pth')
dl('https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/onnx/model_quantized.onnx','model_quantized.onnx')
dl('https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/onnx/model.onnx','model.onnx')
dl('https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/voices/af_heart.bin','af_heart.bin')
dl('https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/voices/jf_alpha.bin','jf_alpha.bin')
for name in ['kokoro-v1_0.pth','model_quantized.onnx','model.onnx']:
    h=hashlib.sha256()
    with open(out/name,'rb') as f:
        while True:
            b=f.read(1<<20)
            if not b: break
            h.update(b)
    print(name, (out/name).stat().st_size, h.hexdigest())
