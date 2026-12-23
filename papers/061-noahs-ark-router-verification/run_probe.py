import json, re, subprocess, sys, time, urllib.request, os, signal

LLAMA_DIR = "~/workspace/goals/goal/hidden_files/audit-034/llama-b12818"
SYSTEM = "あなたはローカルLLMアプリの意図分類ルーターです。ユーザーの入力を chat / code / rag / agent の4クラスのいずれかに分類し、必ず {\"route\":\"<class>\"} の1行JSONのみを出力してください。"

def run(model, port, outname):
    proc = subprocess.Popen([os.path.join(LLAMA_DIR,"llama-server"),"-m",model,"-c","2048","-np","1","--jinja","--host","127.0.0.1","--port",str(port),"-t","4"],
        stdout=open(f"server-{outname}.log","wb"), stderr=subprocess.STDOUT)
    try:
        for _ in range(120):
            time.sleep(0.5)
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2); break
            except Exception: pass
        items = json.load(open("probe-items.json"))
        results=[]
        for it in items:
            body=json.dumps({"messages":[{"role":"system","content":SYSTEM},{"role":"user","content":it["text"]}],"temperature":0,"max_tokens":32}).encode()
            req=urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", data=body, headers={"Content-Type":"application/json"})
            t0=time.perf_counter()
            try:
                resp=json.load(urllib.request.urlopen(req, timeout=120))
                raw=resp["choices"][0]["message"]["content"]
                usage=resp.get("usage",{}); timings=resp.get("timings",{})
            except Exception as e:
                raw=f"ERROR: {e}"; usage={}; timings={}
            dt=(time.perf_counter()-t0)*1000
            m=re.search(r'\{\s*"route"\s*:\s*"(chat|code|rag|agent)"\s*\}', raw)
            valid = False
            try:
                parsed=json.loads(raw.strip()); valid = isinstance(parsed,dict) and set(parsed.keys())=={"route"} and parsed["route"] in ("chat","code","rag","agent")
            except Exception: pass
            results.append({**it,"raw":raw,"predicted":m.group(1) if m else None,"strict_valid_json":valid,"correct": (m.group(1)==it["expected"]) if m else False,"latency_ms_client":round(dt,1),"usage":usage,"timings":timings})
            print(outname, it["id"], it["expected"], "->", results[-1]["predicted"], results[-1]["correct"], flush=True)
        json.dump(results, open(f"probe-{outname}.json","w"), ensure_ascii=False, indent=1)
        ok=sum(r["correct"] for r in results); v=sum(r["strict_valid_json"] for r in results)
        print(outname, "accuracy", ok, "/", len(results), "strictJSON", v)
    finally:
        proc.send_signal(signal.SIGTERM)
        try: proc.wait(timeout=10)
        except Exception: proc.kill()

if __name__=="__main__":
    run(sys.argv[1], int(sys.argv[2]), sys.argv[3])
