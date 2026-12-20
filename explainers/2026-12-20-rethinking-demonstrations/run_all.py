#!/usr/bin/env python3
"""Build prompts + manifest for runner.c, then collect outputs into results.json.
Order: task by task, condition by condition (KV prefix reuse). Priority fixed in
criteria.md: A > B(3 seeds) > C > D. Usage: run_all.py prepare | collect
"""
import json, os, re, sys, time
import measure as M

OUT = M.OUT
P = os.path.join(OUT, "prompts"); O = os.path.join(OUT, "outputs")
N_PREDICT = 16

def jobs():
    js = []
    for task in M.TASKS:
        for cond in M.CONDITIONS:
            for i, (x, gold) in enumerate(M.TASKS[task]["tests"], 1):
                js.append(dict(name=f"{task}-{cond}-{i:02d}", task=task, condition=cond,
                               id=i, temp=0.0, seed=42, prompt=M.render(task, cond, x)))
    return js

if sys.argv[1] == "prepare":
    os.makedirs(P, exist_ok=True); os.makedirs(O, exist_ok=True)
    js = jobs()
    with open(os.path.join(OUT, "manifest.tsv"), "w") as f:
        for j in js:
            pf = os.path.join(P, j["name"] + ".txt")
            open(pf, "w").write(f"<|im_start|>user\n{j['prompt']}<|im_end|>\n<|im_start|>assistant\n")
            f.write("\t".join([j["name"], str(j["temp"]), str(j["seed"]), str(N_PREDICT),
                               pf, os.path.join(O, j["name"] + ".txt")]) + "\n")
    json.dump([{k: v for k, v in j.items() if k != "prompt"} | {"prompt_chars": len(j["prompt"])}
               for j in js], open(os.path.join(OUT, "jobs.json"), "w"), indent=1)
    print(len(js), "jobs")

elif sys.argv[1] == "collect":
    timing = {}
    for fn in sorted(os.listdir(OUT)):
        if fn.startswith("run") and fn.endswith(".log"):
            for line in open(os.path.join(OUT, fn)):
                m = re.match(r"(\S+) prompt_tokens=(\d+) reused=(\d+) prompt_s=([\d.]+) gen_tokens=(\d+) total_s=([\d.]+) stop=(\S+)", line)
                if m:
                    timing[m.group(1)] = dict(prompt_tokens=int(m.group(2)), kv_reused_tokens=int(m.group(3)),
                                              prompt_seconds=float(m.group(4)), gen_tokens=int(m.group(5)),
                                              seconds=float(m.group(6)), stop=m.group(7))
    results = {
      "paper": "Rethinking the Role of Demonstrations: What Makes In-Context Learning Work? (Min et al. 2022, arXiv:2202.12837)",
      "model": "Qwen2.5-1.5B-Instruct Q4_K_M (GGUF, qwen2.5-1.5b-instruct-q4_k_m.gguf)",
      "engine": "llama.cpp libllama 0.9.0-dev (build 1, commit 827466b), custom runner.c loading the model once, 1 generation thread, KV common-prefix reuse within a condition (speed only; the divergent suffix is removed and re-decoded)",
      "environment": "no GPU, shared CPU (4 vCPU assigned), 7.8 GiB RAM, n_ctx 4096, local only, no external APIs, zero cost",
      "generation": f"greedy temp 0, seed 42, n_predict {N_PREDICT}, chat template wrapper, k=8 demos, 24 tests per task (12 per class)",
      "collected_at": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
      "tasks": {t: dict(labels=M.TASKS[t]["labels"], instruction=M.TASKS[t]["instruction"],
                        demos=M.TASKS[t]["demos"], tests=M.TASKS[t]["tests"],
                        conditions={c: M.demo_labels(t, c)[1] for c in M.CONDITIONS})
                for t in M.TASKS},
      "prompt_example_sentiment_B_random_s101_test01": M.render("sentiment", "B_random_s101", M.TASKS["sentiment"]["tests"][0][0]),
      "prompt_example_novel_A_correct_test01": M.render("novel", "A_correct", M.TASKS["novel"]["tests"][0][0]),
      "records": [], "missing": [],
    }
    for j in json.load(open(os.path.join(OUT, "jobs.json"))):
        of = os.path.join(O, j["name"] + ".txt")
        if j["name"] not in timing or not os.path.exists(of):
            results["missing"].append(j["name"]); continue
        raw = open(of).read()
        x, gold = M.TASKS[j["task"]]["tests"][j["id"] - 1]
        pred, clean = M.extract(j["task"], raw)
        results["records"].append(dict(
            name=j["name"], task=j["task"], condition=j["condition"], id=j["id"],
            input=x, gold=gold, raw_output=raw, pred=pred, correct=(pred == gold),
            clean_one_word=clean,
            failure=(None if pred == gold else ("format_violation" if pred is None else "content_error")),
            prompt_chars=j["prompt_chars"], temp=j["temp"], seed=j["seed"], **timing[j["name"]]))
    json.dump(results, open(os.path.join(OUT, "results.json"), "w"), ensure_ascii=False, indent=1)
    print(len(results["records"]), "records, missing", results["missing"])
