import json, subprocess, time, urllib.request, os, signal, sys, math
BIN=os.path.expanduser("~/workspace/goals/goal/hidden_files/audit-046/llama-b12934/llama-server")
corpus=json.load(open(os.path.join(os.path.dirname(__file__),"probe-corpus.json")))
docs=[d["text"] for d in corpus["docs"]]; ids=[d["id"] for d in corpus["docs"]]
queries=[a["q"] for a in corpus["answerable"]]+[u["q"] for u in corpus["unanswerable"]]
def run(model, port):
    t0=time.time()
    p=subprocess.Popen([BIN,"-m",model,"--reranking","--pooling","rank","-c","512","-t","4","--port",str(port),"--host","127.0.0.1"], stdout=open(f"probe-{port}.server.log","wb"), stderr=subprocess.STDOUT)
    try:
        # wait for health
        ok=False
        while time.time()-t0<120:
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2); ok=True; break
            except Exception: time.sleep(0.5)
        load_s=time.time()-t0
        assert ok, "server did not start"
        results={}; lat=[]
        for q in queries:
            body=json.dumps({"query":q,"documents":docs}).encode()
            req=urllib.request.Request(f"http://127.0.0.1:{port}/rerank", data=body, headers={"Content-Type":"application/json"})
            ts=time.time(); resp=json.load(urllib.request.urlopen(req, timeout=120)); lat.append(time.time()-ts)
            results[q]={ids[r["index"]]: r["relevance_score"] for r in resp["results"]}
        # VmHWM
        hwm=None
        for line in open(f"/proc/{p.pid}/status"):
            if line.startswith("VmHWM"): hwm=int(line.split()[1])
        return {"load_s":load_s,"latency_per_query_s":lat,"results":results,"vmhwm_kib":hwm}
    finally:
        p.send_signal(signal.SIGTERM)
        try: p.wait(timeout=10)
        except Exception: p.kill()
out={}
out["q4"]=run("akal-rerank-indo-q4_k_m.gguf", 18154)
out["q8"]=run("akal-rerank-indo-q8_0.gguf", 18155)
json.dump(out, open("probe-results.json","w"), ensure_ascii=False, indent=1)
print("done", out["q4"]["load_s"], out["q8"]["load_s"], out["q4"]["vmhwm_kib"], out["q8"]["vmhwm_kib"])
