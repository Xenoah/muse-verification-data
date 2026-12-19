#!/usr/bin/env python3
"""Build prompts + manifest for runner.c, then collect outputs into results.json.
Order: A/B/C greedy (condition by condition, so the KV prefix is reused), then
the temperature samples. Usage: run_all.py prepare | collect
"""
import json, os, re, sys, time
import measure as M

OUT = M.OUT
P = os.path.join(OUT, "prompts"); O = os.path.join(OUT, "outputs")
N_PREDICT = 260

def jobs():
    js = []
    for cond in M.CONDITIONS:
        for pid,q,gold,_,ns,trap in M.TESTS:
            js.append(dict(kind="greedy",condition=cond,id=pid,temp=0.0,seed=42,
                           prompt=M.render(cond,q)))
    for cond in ("A_cot","B_contrastive"):
        for pid,q,gold,_,ns,trap in M.TESTS:
            if pid not in M.SAMPLE_IDS: continue
            for s in range(5):
                js.append(dict(kind="sample",condition=cond,id=pid,sample=s,temp=0.7,
                               seed=1000+pid*10+s,prompt=M.render(cond,q)))
    for j in js:
        j["name"] = (f"{j['condition']}-{j['id']:02d}" if j["kind"]=="greedy"
                     else f"s-{j['condition']}-{j['id']:02d}-{j['sample']}")
    return js

if sys.argv[1] == "prepare":
    os.makedirs(P, exist_ok=True); os.makedirs(O, exist_ok=True)
    js = jobs()
    with open(os.path.join(OUT,"manifest.tsv"),"w") as f:
        for j in js:
            pf = os.path.join(P, j["name"]+".txt")
            open(pf,"w").write(f"<|im_start|>user\n{j['prompt']}<|im_end|>\n<|im_start|>assistant\n")
            f.write("\t".join([j["name"], str(j["temp"]), str(j["seed"]), str(N_PREDICT),
                               pf, os.path.join(O, j["name"]+".txt")])+"\n")
    json.dump([{k:v for k,v in j.items() if k!="prompt"} | {"prompt_chars":len(j["prompt"])}
               for j in js], open(os.path.join(OUT,"jobs.json"),"w"), indent=1)
    print(len(js),"jobs;",sum(1 for j in js if j['kind']=='greedy'),"greedy,",
          sum(1 for j in js if j['kind']=='sample'),"samples")

elif sys.argv[1] == "collect":
    timing = {}
    log = os.path.join(OUT,"run.log")
    if os.path.exists(log):
        for line in open(log):
            m = re.match(r"(\S+) prompt_tokens=(\d+) reused=(\d+) prompt_s=([\d.]+) gen_tokens=(\d+) total_s=([\d.]+) stop=(\S+)", line)
            if m:
                timing[m.group(1)] = dict(prompt_tokens=int(m.group(2)), kv_reused_tokens=int(m.group(3)),
                                          prompt_seconds=float(m.group(4)), gen_tokens=int(m.group(5)),
                                          seconds=float(m.group(6)), stop=m.group(7))
    tests = {t[0]: t for t in M.TESTS}
    results = {
      "paper": "Contrastive Chain-of-Thought Prompting (Chia et al. 2023, arXiv:2311.09277)",
      "model": "Qwen2.5-1.5B-Instruct Q4_K_M (GGUF, qwen2.5-1.5b-instruct-q4_k_m.gguf)",
      "engine": "llama.cpp libllama 0.9.0-dev (build 1, commit 827466b), custom runner.c loading the model once, 1 generation thread, KV common-prefix reuse within a condition (speed only)",
      "environment": "no GPU, shared CPU (4 vCPU assigned), 7.8 GiB RAM, n_ctx 4096, local only, no external APIs",
      "generation": f"greedy temp 0 seed 42 for the main comparison; samples temp 0.7, seeds 1000+id*10+sample; n_predict {N_PREDICT}",
      "collected_at": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
      "greedy": [], "samples": [], "missing": [],
    }
    for j in json.load(open(os.path.join(OUT,"jobs.json"))):
        of = os.path.join(O, j["name"]+".txt")
        if j["name"] not in timing or not os.path.exists(of):
            results["missing"].append(j["name"]); continue
        raw = open(of).read().strip()
        pid,q,gold,_,ns,trap = tests[j["id"]]
        pred = M.extract(raw)
        rec = dict(name=j["name"], condition=j["condition"], id=pid, question=q, gold=gold,
                   trap=trap, raw_output=raw, pred_strict=pred,
                   correct_strict=(pred==gold),
                   wrote_wrong_explanation=("wrong explanation" in raw.lower()),
                   prompt_chars=j["prompt_chars"], temp=j["temp"], seed=j["seed"],
                   **timing[j["name"]])
        if j["kind"]=="sample": rec["sample"]=j["sample"]
        results["greedy" if j["kind"]=="greedy" else "samples"].append(rec)
    json.dump(results, open(os.path.join(OUT,"results.json"),"w"), ensure_ascii=False, indent=1)
    for cond in M.CONDITIONS:
        sub=[r for r in results["greedy"] if r["condition"]==cond]
        if sub: print(cond, f"{sum(r['correct_strict'] for r in sub)}/{len(sub)}",
                      "wrong_expl", sum(r['wrote_wrong_explanation'] for r in sub),
                      "no_answer", sum(1 for r in sub if r['pred_strict'] is None),
                      "gen_tokens_avg", round(sum(r['gen_tokens'] for r in sub)/len(sub),1),
                      "prompt_tokens_avg", round(sum(r['prompt_tokens'] for r in sub)/len(sub),1))
    print("samples",len(results["samples"]),"missing",results["missing"])
