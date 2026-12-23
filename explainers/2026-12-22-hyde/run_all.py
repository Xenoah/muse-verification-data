#!/usr/bin/env python3
"""prepare: build prompts+manifest for runner.c. collect: BM25 conditions -> results.json"""
import json, os, sys, time
import measure as M

OUT = M.OUT
P = os.path.join(OUT, "prompts"); O = os.path.join(OUT, "outputs")

def gen_jobs():
    js = []
    for qid, q in M.QUERIES:
        js.append(dict(name=f"{qid}-greedy", qid=qid, kind="greedy", temp=0.0, seed=42, npred=140,
                       prompt=M.PROMPT.format(q=q)))
        for i, seed in enumerate([101, 202, 303, 404], 1):
            js.append(dict(name=f"{qid}-sample{i}", qid=qid, kind=f"sample{i}", temp=0.7, seed=seed, npred=140,
                           prompt=M.PROMPT.format(q=q)))
    return js

if sys.argv[1] == "prepare":
    os.makedirs(P, exist_ok=True); os.makedirs(O, exist_ok=True)
    js = gen_jobs()
    with open(os.path.join(OUT, "manifest.tsv"), "w") as f:
        for j in js:
            pf = os.path.join(P, j["name"] + ".txt")
            open(pf, "w").write(f"<|im_start|>user\n{j['prompt']}<|im_end|>\n<|im_start|>assistant\n")
            f.write("\t".join([j["name"], str(j["temp"]), str(j["seed"]), str(j["npred"]),
                               pf, os.path.join(O, j["name"] + ".txt")]) + "\n")
    json.dump(js, open(os.path.join(OUT, "jobs.json"), "w"), indent=1)
    print(len(js), "jobs")

elif sys.argv[1] == "collect":
    bm = M.BM25(M.DOCS)
    hypos = {}
    missing = []
    for j in json.load(open(os.path.join(OUT, "jobs.json"))):
        of = os.path.join(O, j["name"] + ".txt")
        if not os.path.exists(of):
            missing.append(j["name"]); continue
        hypos.setdefault(j["qid"], {})[j["kind"]] = open(of).read().strip()
    records = []
    for qid, q in M.QUERIES:
        h = hypos.get(qid, {})
        greedy = h.get("greedy", "")
        samples = [h.get(f"sample{i}", "") for i in range(1, 5)]
        conds = {
            "A_query_only": q,
            "B_query_plus_greedy": q + " " + greedy,
            "C_query_plus_4samples": q + " " + " ".join(samples),
            "D_greedy_only": greedy,
        }
        rec = dict(qid=qid, query=q, gold=qid, hypo_greedy=greedy, hypo_samples=samples, conditions={})
        for cname, text in conds.items():
            ranking, scores = bm.rank(text)
            rec["conditions"][cname] = dict(M.metrics(ranking, qid), ranking=ranking[:5])
        records.append(rec)
    agg = {}
    for cname in ["A_query_only", "B_query_plus_greedy", "C_query_plus_4samples", "D_greedy_only"]:
        rs = [r["conditions"][cname] for r in records]
        agg[cname] = {k: round(sum(r[k] for r in rs) / len(rs), 4) for k in ["recall1", "recall5", "mrr"]}
        agg[cname]["ranks"] = [r["rank"] for r in rs]
    results = dict(
        paper="Precise Zero-Shot Dense Retrieval without Relevance Labels (Gao et al., arXiv:2212.10496)",
        model="Qwen2.5-1.5B-Instruct Q4_K_M (GGUF)",
        engine="llama.cpp libllama custom runner.c (same binary as 2026-12-20/21 runs), 1 thread, n_ctx 4096",
        environment="no GPU, shared CPU, 7.8 GiB RAM, local only, zero cost",
        generation="greedy temp0 seed42 + 4 samples temp0.7 seeds 101/202/303/404, n_predict 140, prompt in measure.py PROMPT",
        retriever="BM25 k1=1.5 b=0.75, lowercase alnum tokens, corpus = 20 self-made docs",
        collected_at=time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        missing=missing, aggregate=agg, records=records)
    json.dump(results, open(os.path.join(OUT, "results.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(agg, indent=1))
    print("missing:", missing)
