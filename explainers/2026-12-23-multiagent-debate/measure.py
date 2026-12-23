#!/usr/bin/env python3
"""Multiagent debate (Du et al. 2023) arithmetic measurement, 2026-12-23.
Phase prepare1: initial jobs. Phase prepare2: debate jobs from initial outputs.
Phase collect: extract answers, aggregate conditions A/B/C."""
import json, os, re, sys, time
from collections import Counter

OUT = os.path.dirname(os.path.abspath(__file__))

# 15 expressions, form a + b*c + d - e*f, all operands two-digit. Gold fixed before generation.
EXPRS = [
    "12 + 15*21 + 34 - 18*11",
    "47 + 13*26 + 58 - 22*14",
    "83 + 19*12 + 27 - 31*15",
    "56 + 24*17 + 39 - 13*28",
    "91 + 16*23 + 44 - 27*12",
    "38 + 29*14 + 65 - 19*21",
    "74 + 11*35 + 52 - 24*16",
    "63 + 22*18 + 41 - 35*13",
    "29 + 37*12 + 86 - 14*25",
    "95 + 14*29 + 33 - 21*17",
    "48 + 26*15 + 71 - 12*34",
    "67 + 18*24 + 29 - 33*11",
    "54 + 31*16 + 48 - 17*23",
    "76 + 12*27 + 59 - 28*19",
    "42 + 23*19 + 64 - 15*26",
]
GOLD = [eval(e) for e in EXPRS]

INIT_PROMPT = ("What is the result of {expr}? Work out the calculation step by step, "
               "following the usual order of operations (multiplication before addition and subtraction). "
               "Keep the reasoning brief: at most 5 short plain-text lines, no LaTeX, no markdown. "
               "Make sure to state your final answer at the end of your response in the form Answer: <number>")
DEBATE_PROMPT = ("These are the solutions to the problem from other agents:\n{others}\n\n"
                 "Using the solutions from other agents as additional information, can you provide an updated answer "
                 "to the problem? The original problem is: What is the result of {expr}? "
                 "Check the other agents' calculations carefully, step by step. Keep the reasoning brief: at most 5 short plain-text lines, no LaTeX, no markdown. "
                 "Make sure to state your final answer at the end of your response in the form Answer: <number>")

def wrap(prompt):
    return f"<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n"

def extract(text):
    m = re.findall(r"Answer:\s*(-?\d+)", text)
    if m:
        return int(m[-1]), "answer_form"
    nums = re.findall(r"-?\d+", text)
    if nums:
        return int(nums[-1]), "last_int_fallback"
    return None, "no_number"

if sys.argv[1] == "prepare1":
    P = os.path.join(OUT, "prompts"); O = os.path.join(OUT, "outputs")
    os.makedirs(P, exist_ok=True); os.makedirs(O, exist_ok=True)
    jobs = []
    for i, e in enumerate(EXPRS):
        for a in range(3):
            seed = 100 * i + [11, 22, 33][a]
            jobs.append(dict(name=f"q{i:02d}-init{a}", qid=i, agent=a, kind="init",
                             temp=0.7, seed=seed, npred=220, prompt=INIT_PROMPT.format(expr=e)))
    with open(os.path.join(OUT, "manifest1.tsv"), "w") as f:
        for j in jobs:
            pf = os.path.join(P, j["name"] + ".txt")
            open(pf, "w").write(wrap(j["prompt"]))
            f.write("\t".join([j["name"], str(j["temp"]), str(j["seed"]), str(j["npred"]),
                               pf, os.path.join(O, j["name"] + ".txt")]) + "\n")
    json.dump(jobs, open(os.path.join(OUT, "jobs1.json"), "w"), indent=1)
    print(len(jobs), "initial jobs; gold:", GOLD)

elif sys.argv[1] == "prepare2":
    P = os.path.join(OUT, "prompts"); O = os.path.join(OUT, "outputs")
    init_out = {}
    for j in json.load(open(os.path.join(OUT, "jobs1.json"))):
        of = os.path.join(O, j["name"] + ".txt")
        init_out[(j["qid"], j["agent"])] = open(of).read().strip() if os.path.exists(of) else ""
    jobs = []
    for i, e in enumerate(EXPRS):
        for a in range(3):
            others = "\n\n".join(
                f"Agent {b+1}: {init_out[(i, b)]}" for b in range(3) if b != a)
            seed = 500 + 100 * i + [11, 22, 33][a]
            jobs.append(dict(name=f"q{i:02d}-deb{a}", qid=i, agent=a, kind="debate",
                             temp=0.7, seed=seed, npred=220,
                             prompt=DEBATE_PROMPT.format(expr=e, others=others)))
    with open(os.path.join(OUT, "manifest2.tsv"), "w") as f:
        for j in jobs:
            pf = os.path.join(P, j["name"] + ".txt")
            open(pf, "w").write(wrap(j["prompt"]))
            f.write("\t".join([j["name"], str(j["temp"]), str(j["seed"]), str(j["npred"]),
                               pf, os.path.join(O, j["name"] + ".txt")]) + "\n")
    json.dump(jobs, open(os.path.join(OUT, "jobs2.json"), "w"), indent=1)
    print(len(jobs), "debate jobs")

elif sys.argv[1] == "collect":
    O = os.path.join(OUT, "outputs")
    def load(name):
        p = os.path.join(O, name + ".txt")
        return open(p).read().strip() if os.path.exists(p) else ""
    records = []
    for i, e in enumerate(EXPRS):
        init_txt = [load(f"q{i:02d}-init{a}") for a in range(3)]
        deb_txt = [load(f"q{i:02d}-deb{a}") for a in range(3)]
        init_ans = [extract(t) for t in init_txt]
        deb_ans = [extract(t) for t in deb_txt]
        def majority(ans):
            vals = [v for v, _ in ans if v is not None]
            if not vals:
                return None
            c = Counter(vals).most_common()
            top = [v for v, n in c if n == c[0][1]]
            return ans[0][0] if ans[0][0] in top else top[0]
        rec = dict(qid=i, expr=e, gold=GOLD[i],
                   init_answers=[v for v, _ in init_ans], init_how=[h for _, h in init_ans],
                   debate_answers=[v for v, _ in deb_ans], debate_how=[h for _, h in deb_ans],
                   init_texts=init_txt, debate_texts=deb_txt)
        rec["A_single"] = init_ans[0][0]
        rec["B_majority"] = majority(init_ans)
        rec["C_debate"] = majority(deb_ans)
        for k in ["A_single", "B_majority", "C_debate"]:
            rec[k + "_correct"] = (rec[k] == GOLD[i])
        rec["all_init_wrong_debate_right"] = all(v != GOLD[i] for v, _ in init_ans) and rec["C_debate_correct"]
        rec["init_right_debate_wrong"] = any(v == GOLD[i] for v, _ in init_ans) and not rec["C_debate_correct"]
        records.append(rec)
    agg = {}
    for k in ["A_single", "B_majority", "C_debate"]:
        agg[k] = sum(1 for r in records if r[k + "_correct"]) / len(records)
    results = dict(
        paper="Improving Factuality and Reasoning in Language Models through Multiagent Debate (Du et al., arXiv:2305.14325)",
        model="Qwen2.5-1.5B-Instruct Q4_K_M (GGUF)",
        engine="llama.cpp libllama custom runner.c (same binary as 2026-12-20/21/22 runs), 1 thread, n_ctx 4096",
        environment="no GPU, shared CPU, ~7.8 GiB RAM, local only, zero cost",
        generation="3 agents, temp 0.7, n_predict 100; initial seeds 100*i+(11,22,33), debate seeds 500+100*i+(11,22,33); 1 debate round (paper: 2 rounds, ChatGPT)",
        task="15 self-made arithmetic expressions a + b*c + d - e*f (two-digit operands), gold by Python eval before generation",
        collected_at=time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        aggregate_accuracy=agg,
        all_init_wrong_debate_right=sum(1 for r in records if r["all_init_wrong_debate_right"]),
        init_right_debate_wrong=sum(1 for r in records if r["init_right_debate_wrong"]),
        records=records)
    json.dump(results, open(os.path.join(OUT, "results.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: agg[k] for k in agg}, indent=1))
    print("all-wrong->debate-right:", results["all_init_wrong_debate_right"],
          " init-right->debate-wrong:", results["init_right_debate_wrong"])
    for r in records:
        print(r["qid"], r["expr"], "gold", r["gold"], "init", r["init_answers"], "deb", r["debate_answers"],
              "A", r["A_single_correct"], "B", r["B_majority_correct"], "C", r["C_debate_correct"])
