#!/usr/bin/env python3
"""Prompt Repetition (Leviathan et al. 2025) NameIndex measurement, 2026-12-24.
prepare: build 20 lists x 4 conditions. collect: extract and aggregate."""
import json, os, random, re, sys, time
OUT = os.path.dirname(os.path.abspath(__file__))
FIRST = ["Dale","Peter","Allen","Scott","Hudson","Daphne","Dennis","Henry","Alfred","Bruce","Travis","Rafael","Richard","Walter","Caleb","Ben","Donald","Mark","Steven","Talia","James","Craig","Paul","Samuel","Jacob","Douglas","Orion","Alexander","Eugene","Nelson","Alan","Alberto","Robert","Kenneth","Jeffrey","Chad","Arthur","Liam","Leonard","Carlos","Stephen","Finnian","Gregory","Raymond","Victor","Oscar","Felix","Hugo","Iris","Nora"]
LAST = ["Lopez","Sanchez","Harris","Davis","Leviathan","Kalman","King","Cooper","Usher","Ramirez","Jennings","Rogers","Young","Carter","Sterling","Nightingale","Hanson","Chavez","Curtis","James","Thomas","Evans","Fox","Allen","Johnson","Wright","Morrison","Lee","Ward","Robinson","McCarthy","Price","White","Waters","Callahan","Murphy","Sims","Cruz","Ross","Collins","Phillips","Roberts","Bennett","Foster","Reed","Barnes","Coleman","Fisher","Walsh","Grant"]
rng = random.Random(20261224)
POOL = [f"{a} {b}" for a in FIRST for b in LAST]
LISTS = []
for _ in range(20):
    LISTS.append(rng.sample(POOL, 50))
GOLD = [lst[24] for lst in LISTS]  # 25th name (1-indexed)

def query(lst):
    return ("Here's a list of names:\n\n" + ", ".join(lst) +
            "\n\nWhat's the 25th name? Reply with the name only, in the format: The answer is <NAME>.")

def wrap(p):
    return f"<|im_start|>user\n{p}<|im_end|>\n<|im_start|>assistant\n"

CONDS = {}
def build_prompts():
    jobs = []
    for i, lst in enumerate(LISTS):
        q = query(lst)
        conds = {
            "base": q,
            "rep2": q + "\n\n" + q,
            "rep3": q + "\n\nLet me repeat that:\n\n" + q + "\n\nLet me repeat that one more time:\n\n" + q,
            "pad": q + "\n\nIgnore these periods (they are irrelevant) and answer the above question: " + "." * len(q),
        }
        for cname, p in conds.items():
            jobs.append(dict(name=f"q{i:02d}-{cname}", qid=i, cond=cname, temp=0.0, seed=42, npred=32, prompt=p))
    return jobs

if sys.argv[1] == "prepare":
    P = os.path.join(OUT, "prompts"); O = os.path.join(OUT, "outputs")
    os.makedirs(P, exist_ok=True); os.makedirs(O, exist_ok=True)
    jobs = build_prompts()
    with open(os.path.join(OUT, "manifest.tsv"), "w") as f:
        for j in jobs:
            pf = os.path.join(P, j["name"] + ".txt")
            open(pf, "w").write(wrap(j["prompt"]))
            f.write("\t".join([j["name"], str(j["temp"]), str(j["seed"]), str(j["npred"]), pf, os.path.join(O, j["name"] + ".txt")]) + "\n")
    json.dump(dict(jobs=jobs, lists=LISTS, gold=GOLD), open(os.path.join(OUT, "jobs.json"), "w"), indent=1)
    print(len(jobs), "jobs; gold:", GOLD)

elif sys.argv[1] == "collect":
    O = os.path.join(OUT, "outputs")
    data = json.load(open(os.path.join(OUT, "jobs.json")))
    lists, gold = data["lists"], data["gold"]
    def load(name):
        p = os.path.join(O, name + ".txt")
        return open(p).read().strip() if os.path.exists(p) else ""
    def extract(text, lst):
        m = re.findall(r"The answer is\s+([A-Z][a-z]+ [A-Z][a-z]+)", text)
        if m:
            return m[-1], "answer_form"
        hits = [n for n in lst if n in text]
        if hits:
            return hits[-1], "name_in_text_fallback"
        return None, "no_name"
    records = []
    for i in range(20):
        rec = dict(qid=i, gold=gold[i], answers={}, how={}, texts={})
        for cname in ["base", "rep2", "rep3", "pad"]:
            t = load(f"q{i:02d}-{cname}")
            a, h = extract(t, lists[i])
            rec["answers"][cname] = a; rec["how"][cname] = h; rec["texts"][cname] = t
            rec[cname + "_correct"] = (a == gold[i])
        records.append(rec)
    agg = {}
    for cname in ["base", "rep2", "rep3", "pad"]:
        n = sum(1 for r in records if r[cname + "_correct"])
        agg[cname] = dict(correct=n, total=20, accuracy=n / 20)
    fmt = {c: sum(1 for r in records if r["how"][c] != "answer_form") for c in ["base", "rep2", "rep3", "pad"]}
    results = dict(
        paper="Prompt Repetition Improves Non-Reasoning LLMs (Leviathan, Kalman, Matias, arXiv:2512.14982)",
        model="Qwen2.5-1.5B-Instruct Q4_K_M (GGUF)",
        engine="llama.cpp libllama custom runner.c (same binary as 2026-12-20..23 runs), 1 thread, n_ctx 4096",
        environment="no GPU, shared CPU, ~7.8 GiB RAM, local only, zero cost",
        generation="temp 0 (greedy), n_predict 32, 20 lists x 4 conditions = 80 generations",
        task="NameIndex-style: N=50 names, ask 25th; lists sampled without replacement from name pool, seed 20261224; gold fixed before generation",
        collected_at=time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        aggregate=agg, format_violations=fmt, records=records)
    json.dump(results, open(os.path.join(OUT, "results.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(agg, indent=1)); print("format violations:", fmt)
    for r in records:
        print(r["qid"], "gold", r["gold"], {c: r["answers"][c] for c in ["base","rep2","rep3","pad"]}, {c: r[c+"_correct"] for c in ["base","rep2","rep3","pad"]})
