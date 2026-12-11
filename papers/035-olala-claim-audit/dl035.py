import os, sys, urllib.request, concurrent.futures, time
URL="https://huggingface.co/OVHaiLLM/Olala-v1.0-mini-7A1B-GGUF/resolve/main/Olala-v1.0-mini-7A1B-q5_k_m.gguf"
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"Olala-v1.0-mini-7A1B-q5_k_m.gguf")
req=urllib.request.Request(URL, method="HEAD")
with urllib.request.urlopen(req) as r:
    total=int(r.headers["Content-Length"]); final=r.geturl()
print("total", total, "final host ok", flush=True)
N=12; chunk=(total+N-1)//N
def fetch(i):
    start=i*chunk; end=min(total, start+chunk)-1
    part=f"{OUT}.part{i}"
    have=os.path.getsize(part) if os.path.exists(part) else 0
    if have>=end-start+1: return i, have
    for attempt in range(6):
        try:
            rq=urllib.request.Request(final, headers={"Range": f"bytes={start+have}-{end}"})
            with urllib.request.urlopen(rq) as resp, open(part,"ab") as f:
                while True:
                    b=resp.read(1<<20)
                    if not b: break
                    f.write(b); have+=len(b)
            if have>=end-start+1: return i, have
        except Exception as e:
            print("retry", i, attempt, e, flush=True); time.sleep(2)
    raise RuntimeError(f"part {i} incomplete {have}")
t0=time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=N) as ex:
    for i,have in ex.map(fetch, range(N)): print("part done", i, have, flush=True)
with open(OUT,"wb") as out:
    for i in range(N):
        with open(f"{OUT}.part{i}","rb") as p: 
            while True:
                b=p.read(1<<22)
                if not b: break
                out.write(b)
print("assembled", os.path.getsize(OUT), "secs", round(time.time()-t0,1), flush=True)
