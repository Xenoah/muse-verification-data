#!/usr/bin/env python3
"""Build prompts + manifest for runner.c, then collect outputs into results.json.
Order: A/B greedy paired per problem first, then C, then voting samples, so an
interrupted run still leaves a paired A/B comparison.
Usage: run_all.py prepare | collect
"""
import json, os, re, sys, time
import measure as M

OUT = M.OUT
P = os.path.join(OUT, "prompts"); O = os.path.join(OUT, "outputs")
N_PREDICT = 320

def jobs():
    js = []
    for cond in ("A_simple","B_complex"):
        for pid,q,gold,_,ns in M.TESTS:
            js.append(dict(kind="greedy",condition=cond,id=pid,temp=0.0,seed=42,
                           prompt=M.render(M.CONDITIONS[cond], q)))
    for pid,q,gold,_,ns in M.TESTS:
        js.append(dict(kind="greedy",condition="C_many_simple",id=pid,temp=0.0,seed=42,
                       prompt=M.render(M.CONDITIONS["C_many_simple"], q)))
    for pid,q,gold,_,ns in M.TESTS:
        if pid not in M.VOTING_IDS: continue
        for s in range(6):
            js.append(dict(kind="voting",condition="B_complex",id=pid,sample=s,
                           temp=0.7,seed=1000+pid*10+s,
                           prompt=M.render(M.COMPLEX, q)))
    for j in js:
        j["name"] = (f"{j['condition']}-{j['id']:02d}" if j["kind"]=="greedy"
                     else f"vote-{j['id']:02d}-s{j['sample']}")
    return js

if sys.argv[1] == "prepare":
    os.makedirs(P, exist_ok=True); os.makedirs(O, exist_ok=True)
    js = jobs()
    with open(os.path.join(OUT,"manifest.tsv"),"w") as f:
        for j in js:
            pf = os.path.join(P, j["name"]+".txt")
            # same chat wrapping as the 2026-12-16 run
            open(pf,"w").write(f"<|im_start|>user\n{j['prompt']}<|im_end|>\n<|im_start|>assistant\n")
            f.write("\t".join([j["name"], str(j["temp"]), str(j["seed"]), str(N_PREDICT),
                               pf, os.path.join(O, j["name"]+".txt")])+"\n")
    json.dump([{k:v for k,v in j.items() if k!="prompt"} | {"prompt_chars":len(j["prompt"])}
               for j in js], open(os.path.join(OUT,"jobs.json"),"w"), indent=1)
    print(len(js), "jobs;", sum(1 for j in js if j['kind']=='greedy'), "greedy,",
          sum(1 for j in js if j['kind']=='voting'), "voting")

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
      "paper": "Complexity-Based Prompting for Multi-Step Reasoning (Fu et al. 2023, arXiv:2210.00720v2)",
      "model": "Qwen2.5-1.5B-Instruct Q4_K_M (GGUF, qwen2.5-1.5b-instruct-q4_k_m.gguf)",
      "engine": "llama.cpp libllama 0.9.0-dev (build 1, commit 827466b, GNU 13.3.0), custom runner.c loading the model once (mmap+mlock), 1 generation thread, KV cache common-prefix reuse within a condition (speed only; the divergent suffix is removed and re-decoded, so jobs cannot see each other)",
      "environment": "no GPU, AMD EPYC 9D64, 4 vCPU assigned (shared), 7.8 GiB RAM, n_ctx 4096, 4 threads, local only, no external APIs. A resident ACE-Music worker was using >1 CPU and heavy disk I/O throughout, which is why per-prompt llama-cli processes were unusable (30-token bench: 9m21s).",
      "generation": f"greedy temp 0 seed 42 for the main comparison; voting temp 0.7, seeds 1000+id*10+sample; n_predict {N_PREDICT}; stop at end-of-generation token",
      "collected_at": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
      "greedy": [], "voting_samples": [], "missing": [],
    }
    for j in json.load(open(os.path.join(OUT,"jobs.json"))):
        of = os.path.join(O, j["name"]+".txt")
        if j["name"] not in timing or not os.path.exists(of):
            results["missing"].append(j["name"]); continue
        raw = open(of).read().strip()
        m = re.search(r"\nQuestion:", raw)   # invented follow-up question, if any
        truncated = bool(m)
        if m: raw = raw[:m.start()].strip()
        pid,q,gold,_,ns = tests[j["id"]]
        pred = M.extract(raw); steps, how = M.count_steps(raw)
        ok, err = M.score(pred, gold)
        rec = dict(name=j["name"], condition=j["condition"], id=pid, question=q, gold=gold,
                   steps_needed_approx=ns, raw_output=raw, pred=pred, correct=ok,
                   error_type=err, output_steps=steps, steps_counted_by=how,
                   cut_invented_question=truncated, prompt_chars=j["prompt_chars"],
                   temp=j["temp"], seed=j["seed"], **timing[j["name"]])
        if j["kind"] == "voting": rec["sample"] = j["sample"]
        results["greedy" if j["kind"]=="greedy" else "voting_samples"].append(rec)
    json.dump(results, open(os.path.join(OUT,"results.json"),"w"), ensure_ascii=False, indent=1)
    for cond in ("A_simple","B_complex","C_many_simple"):
        sub = [r for r in results["greedy"] if r["condition"]==cond]
        if sub:
            print(cond, f"{sum(r['correct'] for r in sub)}/{len(sub)}",
                  "avg_steps", round(sum(r['output_steps'] for r in sub)/len(sub),2),
                  "steps", [r['output_steps'] for r in sorted(sub,key=lambda r:r['id'])])
    print("voting samples", len(results["voting_samples"]), "missing", results["missing"])
