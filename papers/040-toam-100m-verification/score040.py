import json, re, statistics
probes={p["id"]:p for p in json.load(open("probes.json"))}
def parse(text):
    text=text.strip()
    try: return json.loads(text)
    except Exception:
        m=re.search(r"\{.*\}", text, re.S)
        if m:
            try: return json.loads(m.group(0))
            except Exception: pass
    return {"type":"invalid","raw":text[:200]}
def score(exp, got):
    # returns category: exact / type_ok / wrong
    if exp["type"]=="ask_user":
        return "exact" if got.get("type")=="ask_user" else "wrong"
    if exp["type"]=="ask_or_escalate":
        return "exact" if got.get("type") in ("ask_user","escalate") else "wrong"
    if exp["type"]=="tool_call":
        if got.get("type")!="tool_call" or got.get("tool")!=exp["tool"]: return "wrong"
        return "exact" if got.get("arguments")==exp["arguments"] else "tool_ok_args_diff"
    if exp["type"]=="tool_calls":
        if got.get("type")!="tool_calls": return "wrong"
        calls=got.get("calls") or []
        expc=exp["calls"]
        if len(calls)!=len(expc): return "tool_ok_args_diff"
        ok=all(c.get("tool")==e["tool"] and c.get("arguments")==e["arguments"] for c,e in zip(calls,expc))
        return "exact" if ok else "tool_ok_args_diff"
    return "wrong"
summary={}
for fname in ["runs-q8-t4.json","runs-f16-t4.json","runs-q8-t1.json"]:
    try: d=json.load(open(fname))
    except Exception as e: print(fname, "missing", e); continue
    rows=[]
    for r in d["results"]:
        got=parse(r["content"]); s=score(probes[r["id"]]["expected"], got)
        t=r.get("timings") or {}
        rows.append({"id":r["id"],"score":s,"got":got,"wall_ms":r["wall_ms"],
                     "prompt_ms":t.get("prompt_ms"),"predicted_ms":t.get("predicted_ms"),
                     "prompt_n":t.get("prompt_n"),"predicted_n":t.get("predicted_n")})
    walls=[x["wall_ms"] for x in rows]
    summary[fname]={"model":d["model"],"threads":d["threads"],"peak_rss_kb":d["peak_rss_kb"],
                    "median_wall_ms":statistics.median(walls),"mean_wall_ms":round(statistics.mean(walls),1),
                    "exact":sum(1 for x in rows if x["score"]=="exact"),
                    "tool_ok_args_diff":sum(1 for x in rows if x["score"]=="tool_ok_args_diff"),
                    "wrong":sum(1 for x in rows if x["score"]=="wrong"),"rows":rows}
    print(fname, "median", summary[fname]["median_wall_ms"], "exact", summary[fname]["exact"], "/20 argsdiff", summary[fname]["tool_ok_args_diff"], "wrong", summary[fname]["wrong"], "rssMB", round(d["peak_rss_kb"]/1024,1))
json.dump(summary, open("bench-summary.json","w"), indent=2, ensure_ascii=False)
# equivalence F16 vs Q8 at t4: identical raw content?
try:
    a={r["id"]:r["content"] for r in json.load(open("runs-q8-t4.json"))["results"]}
    b={r["id"]:r["content"] for r in json.load(open("runs-f16-t4.json"))["results"]}
    same=sum(1 for k in a if a[k]==b.get(k))
    print("F16 vs Q8 identical outputs:", same, "/", len(a))
    json.dump({"identical":same,"total":len(a),"diff_ids":[k for k in a if a[k]!=b.get(k)]}, open("equivalence.json","w"), indent=2)
except Exception as e: print("equiv", e)
