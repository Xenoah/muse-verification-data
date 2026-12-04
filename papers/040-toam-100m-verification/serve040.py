import subprocess, json, time, sys, os, urllib.request, signal
BIN=os.path.expanduser("~/workspace/goals/goal/hidden_files/audit-034/llama-b12818")
env=dict(os.environ, LD_LIBRARY_PATH=BIN+":"+os.environ.get("LD_LIBRARY_PATH",""))
probes=json.load(open("probes.json"))
def peak_rss_kb(pid):
    try:
        with open(f"/proc/{pid}/status") as f:
            for line in f:
                if line.startswith("VmHWM:"): return int(line.split()[1])
    except Exception: return None
def run(model, threads, port):
    proc=subprocess.Popen([f"{BIN}/llama-server","-m",model,"-c","2048","-t",str(threads),"--port",str(port),"--host","127.0.0.1"],stdout=open(f"server-{port}.log","wb"),stderr=subprocess.STDOUT,env=env)
    try:
        for _ in range(120):
            time.sleep(0.5)
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/health",timeout=2) as r:
                    if r.status==200: break
            except Exception: pass
        results=[]
        for p in probes:
            body=json.dumps({"prompt":p["prompt"],"temperature":0,"n_predict":256,"cache_prompt":False}).encode()
            req=urllib.request.Request(f"http://127.0.0.1:{port}/completion",data=body,headers={"Content-Type":"application/json"})
            t0=time.perf_counter()
            with urllib.request.urlopen(req,timeout=300) as r: d=json.load(r)
            dt=(time.perf_counter()-t0)*1000
            results.append({"id":p["id"],"wall_ms":round(dt,1),"content":d.get("content",""),
                            "tokens_predicted":d.get("tokens_predicted"),
                            "timings":d.get("timings")})
            print(p["id"], round(dt), repr(d.get("content","")[:80]), flush=True)
        rss=peak_rss_kb(proc.pid)
        return results, rss
    finally:
        proc.send_signal(signal.SIGTERM)
        try: proc.wait(timeout=10)
        except Exception: proc.kill()
if __name__=="__main__":
    model, threads, port, outfile = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    res, rss = run(model, threads, port)
    json.dump({"model":model,"threads":threads,"peak_rss_kb":rss,"results":res}, open(outfile,"w"), indent=2, ensure_ascii=False)
    print("peak_rss_kb", rss)
