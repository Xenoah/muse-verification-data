import json, re, subprocess, sys, time, urllib.request, os, signal, statistics

LLAMA_DIR = "~/workspace/goals/goal/hidden_files/audit-034/llama-b12818"
CARD_SYSTEM = "あなたはローカルLLMアプリの意図分類ルーターです。ユーザーの入力を chat / code / rag / agent の4クラスのいずれかに分類し、必ず {\"route\":\"<class>\"} の1行JSONのみを出力してください。"
CLASSES = ("chat","code","rag","agent")

def load_author_items():
    items=[]
    with open("/tmp/Noahs-Ark/training/router-126m/eval/router_val_60.jsonl", encoding="utf-8") as f:
        for i,line in enumerate(f):
            if not line.strip(): continue
            r=json.loads(line)
            items.append({"id":i+1,"expected":r["sub"],"text":r["user"],"system_in_file":r["system"]})
    return items

def load_own_items(system_mode):
    raw=json.load(open("probe-items.json"))
    return [{"id":it["id"],"expected":it["expected"],"text":it["text"],"system_in_file":"あなたはllm-desktopの意図ルーターです。ユーザー入力を分類し、{\"route\":\"chat\"|\"code\"|\"rag\"|\"agent\"}のJSONのみを1行で出力してください。"} for it in raw]

def run(model, port, tag, items, system_mode):
    proc = subprocess.Popen([os.path.join(LLAMA_DIR,"llama-server"),"-m",model,"-c","2048","-np","1","--jinja","--host","127.0.0.1","--port",str(port),"-t","4"],
        stdout=open(f"server-{tag}.log","wb"), stderr=subprocess.STDOUT)
    try:
        for _ in range(120):
            time.sleep(0.5)
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2); break
            except Exception: pass
        results=[]
        for it in items:
            sysp = it["system_in_file"] if system_mode=="file" else CARD_SYSTEM
            body=json.dumps({"messages":[{"role":"system","content":sysp},{"role":"user","content":it["text"]}],"temperature":0,"max_tokens":24}).encode()
            req=urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", data=body, headers={"Content-Type":"application/json"})
            t0=time.perf_counter()
            try:
                resp=json.load(urllib.request.urlopen(req, timeout=120))
                raw=resp["choices"][0]["message"]["content"]; timings=resp.get("timings",{})
            except Exception as e:
                raw=f"ERROR: {e}"; timings={}
            dt=(time.perf_counter()-t0)*1000
            valid=False; pred=None
            try:
                p=json.loads(raw.strip())
                if isinstance(p,dict) and set(p.keys())=={"route"} and p["route"] in CLASSES:
                    valid=True; pred=p["route"]
            except Exception: pass
            results.append({"id":it["id"],"expected":it["expected"],"text":it["text"],"raw":raw,"predicted":pred,"strict_valid_json":valid,"correct":pred==it["expected"],"latency_ms_client":round(dt,1),"timings":timings})
        json.dump(results, open(f"probe-{tag}.json","w"), ensure_ascii=False, indent=1)
        ok=sum(r["correct"] for r in results); v=sum(r["strict_valid_json"] for r in results)
        lat=[r["timings"].get("predicted_ms",0)+r["timings"].get("prompt_ms",0) for r in results]
        per={}
        for c in CLASSES:
            sub=[r for r in results if r["expected"]==c]; per[c]=f"{sum(r['correct'] for r in sub)}/{len(sub)}"
        print(tag, "acc", ok, "/", len(results), "strictJSON", v, "median_total_ms(server timings)", round(statistics.median(lat),1), "per-class", per, flush=True)
        return results
    finally:
        proc.send_signal(signal.SIGTERM)
        try: proc.wait(timeout=10)
        except Exception: proc.kill()

if __name__=="__main__":
    author = load_author_items()
    print("author items:", len(author))
    from collections import Counter; print(Counter(i["expected"] for i in author))
    own = load_own_items("card")
    F16="models/Noahs-Ark-Router-126M-F16.gguf"; Q8="models/Noahs-Ark-Router-126M-Q8_0.gguf"
    run(F16, 18162, "author-filesys-f16", author, "file")
    run(Q8, 18163, "author-filesys-q8", author, "file")
    run(F16, 18164, "author-cardsys-f16", author, "card")
    run(F16, 18165, "own-filesys-f16", own, "file")
    run(Q8, 18166, "own-filesys-q8", own, "file")
