#!/usr/bin/env python3
"""Batch Prompting (Cheng et al. 2023) measurement, 2026-12-25.
prepare: build 24 arithmetic problems x 3 conditions (standard / batch4 / batch6).
collect: parse runner log + outputs, aggregate tokens, time, accuracy."""
import json, os, re, sys, time
OUT = os.path.dirname(os.path.abspath(__file__))

# (problem text, python expression for the gold answer) -- gold fixed before any generation
PROBLEMS = [
    ("A baker makes 7 trays with 12 muffins on each tray. He sells 29 muffins in the morning. How many muffins are left?", 7*12-29),
    ("Sara has 5 boxes with 18 pencils in each box. She gives 4 pencils to each of her 9 friends. How many pencils does she have left?", 5*18-4*9),
    ("A train travels 63 kilometers every hour. How many kilometers does it travel in 8 hours?", 63*8),
    ("Tom reads 24 pages every day. His book has 312 pages and he has already read 96 pages. How many more days does he need to finish the book?", (312-96)//24),
    ("A shop sells notebooks for 6 dollars each. Maria buys 13 notebooks and pays with a 100 dollar bill. How much change does she get?", 100-13*6),
    ("There are 9 classrooms with 28 students in each classroom. 17 students are absent today. How many students are present?", 9*28-17),
    ("A farmer collects 15 eggs from each of 11 baskets. He packs them into cartons of 5 eggs. How many cartons does he fill?", 15*11//5),
    ("Lisa runs 4 kilometers in the morning and 3 kilometers in the evening every day. How many kilometers does she run in 12 days?", (4+3)*12),
    ("A warehouse stores 240 bottles in crates of 8 bottles. How many crates are there?", 240//8),
    ("Ken had 87 stickers. He buys 6 packs with 15 stickers in each pack. How many stickers does he have now?", 87+6*15),
    ("A movie theater has 14 rows with 19 seats in each row. 203 people are seated. How many seats are empty?", 14*19-203),
    ("Anna bakes cookies for 5 days. Each day she bakes 3 batches of 16 cookies. How many cookies does she bake in total?", 5*3*16),
    ("A bus carries 46 passengers. At the first stop 13 passengers get off and 8 get on. How many passengers are on the bus now?", 46-13+8),
    ("Peter saves 25 dollars every week. How many weeks does he need to save 475 dollars?", 475//25),
    ("A garden has 8 rows of tomato plants with 17 plants in each row. 29 plants die. How many plants survive?", 8*17-29),
    ("Each shelf holds 22 books. A library has 16 shelves fully filled and one more shelf with 9 books. How many books are there in total?", 16*22+9),
    ("A factory produces 135 toys per day. How many toys does it produce in 6 days?", 135*6),
    ("Nina buys 4 shirts for 18 dollars each and a hat for 23 dollars. How much does she spend in total?", 4*18+23),
    ("A rope 96 meters long is cut into pieces of 6 meters each. How many pieces are there?", 96//6),
    ("There are 7 bags with 24 marbles in each bag. Jack takes 58 marbles out of the bags. How many marbles remain in the bags?", 7*24-58),
    ("A school prints 18 worksheets for each of its 23 classes. How many worksheets does it print?", 18*23),
    ("Omar walks 1500 meters to school and the same distance back home every day. How many meters does he walk in 5 school days?", 1500*2*5),
    ("A tank holds 500 liters of water. 275 liters are used on Monday and 118 liters on Tuesday. How many liters remain?", 500-275-118),
    ("Each of the 12 workers packs 45 boxes per hour. How many boxes do they pack in one hour together?", 12*45),
]
GOLD = [a for _, a in PROBLEMS]

HEADER = ("Solve each arithmetic problem step by step briefly, then give the final answer "
          "in the format shown in the examples.\n\n"
          "Example 1:\n"
          "Problem: A florist has 6 vases with 11 flowers in each vase. She sells 20 flowers. How many flowers are left?\n"
          "Solution: 6 x 11 = 66 flowers at first. 66 - 20 = 46. The answer is 46.\n\n"
          "Example 2:\n"
          "Problem: A parking lot has 10 rows with 15 spaces in each row. 87 cars are parked. How many spaces are free?\n"
          "Solution: 10 x 15 = 150 spaces in total. 150 - 87 = 63. The answer is 63.\n\n")

def wrap(p):
    return f"<|im_start|>user\n{p}<|im_end|>\n<|im_start|>assistant\n"

def build_jobs():
    jobs = []
    # A: standard, one problem per call
    for i, (q, _) in enumerate(PROBLEMS):
        p = HEADER + f"Problem: {q}\nSolution:"
        jobs.append(dict(name=f"std-q{i:02d}", cond="std", qids=[i], temp=0.0, seed=42, npred=48, prompt=p))
    # B: batch of 4
    for g in range(6):
        idx = list(range(g*4, g*4+4))
        body = "".join(f"[{k+1}] Problem: {PROBLEMS[i][0]}\n" for k, i in enumerate(idx))
        p = (HEADER + "Now solve the following problems. For each problem, write a brief solution on one line "
             "starting with its number, like \"[1] ... The answer is X.\".\n\n" + body)
        jobs.append(dict(name=f"b4-g{g}", cond="batch4", qids=idx, temp=0.0, seed=42, npred=192, prompt=p))
    # C: batch of 6
    for g in range(4):
        idx = list(range(g*6, g*6+6))
        body = "".join(f"[{k+1}] Problem: {PROBLEMS[i][0]}\n" for k, i in enumerate(idx))
        p = (HEADER + "Now solve the following problems. For each problem, write a brief solution on one line "
             "starting with its number, like \"[1] ... The answer is X.\".\n\n" + body)
        jobs.append(dict(name=f"b6-g{g}", cond="batch6", qids=idx, temp=0.0, seed=42, npred=288, prompt=p))
    return jobs

if sys.argv[1] == "prepare":
    P = os.path.join(OUT, "prompts"); O = os.path.join(OUT, "outputs")
    os.makedirs(P, exist_ok=True); os.makedirs(O, exist_ok=True)
    jobs = build_jobs()
    with open(os.path.join(OUT, "manifest.tsv"), "w") as f:
        for j in jobs:
            pf = os.path.join(P, j["name"] + ".txt")
            open(pf, "w").write(wrap(j["prompt"]))
            f.write("\t".join([j["name"], str(j["temp"]), str(j["seed"]), str(j["npred"]), pf, os.path.join(O, j["name"] + ".txt")]) + "\n")
    json.dump(dict(jobs=jobs, problems=[q for q, _ in PROBLEMS], gold=GOLD), open(os.path.join(OUT, "jobs.json"), "w"), indent=1)
    print(len(jobs), "jobs; gold:", GOLD)

elif sys.argv[1] == "collect":
    # parse runner log for tokens/time
    stats = {}
    for line in open(os.path.join(OUT, "run.log")):
        m = re.match(r"(\S+) prompt_tokens=(\d+) reused=(\d+) prompt_s=([\d.]+) gen_tokens=(\d+) total_s=([\d.]+)", line)
        if m:
            stats[m.group(1)] = dict(prompt_tokens=int(m.group(2)), gen_tokens=int(m.group(5)), total_s=float(m.group(6)))
    data = json.load(open(os.path.join(OUT, "jobs.json")))
    jobs, gold = data["jobs"], data["gold"]
    def load(name):
        p = os.path.join(OUT, "outputs", name + ".txt")
        return open(p).read().strip() if os.path.exists(p) else ""
    per_q = {}   # qid -> dict(cond -> (answer, how, correct))
    raw = {}
    for j in jobs:
        text = load(j["name"]); raw[j["name"]] = text
        if j["cond"] == "std":
            m = re.findall(r"The answer is\s+(-?[\d,]+)", text)
            ans = int(m[-1].replace(",", "")) if m else None
            per_q.setdefault(j["qids"][0], {})["std"] = (ans, "answer_form" if m else "no_answer_form")
        else:
            found = {}
            for m in re.finditer(r"\[(\d+)\][^\[\n]*?The answer is\s+(-?[\d,]+)", text):
                found[int(m.group(1))] = int(m.group(2).replace(",", ""))
            for k, qid in enumerate(j["qids"]):
                ans = found.get(k+1)
                per_q.setdefault(qid, {})[j["cond"]] = (ans, "answer_form" if ans is not None else "missing_or_format")
    conds = ["std", "batch4", "batch6"]
    agg = {}
    for c in conds:
        js = [j for j in jobs if j["cond"] == c]
        tot_tok = sum(stats[j["name"]]["prompt_tokens"] + stats[j["name"]]["gen_tokens"] for j in js if j["name"] in stats)
        tot_time = sum(stats[j["name"]]["total_s"] for j in js if j["name"] in stats)
        correct = sum(1 for q in range(24) if per_q.get(q, {}).get(c, (None,))[0] == gold[q])
        fmt = sum(1 for q in range(24) if per_q.get(q, {}).get(c, (None, "missing"))[1] != "answer_form")
        agg[c] = dict(calls=len(js), total_tokens=tot_tok, tokens_per_q=round(tot_tok/24, 1),
                      total_time_s=round(tot_time, 1), correct=correct, total=24,
                      accuracy=round(correct/24, 4), format_violations=fmt)
    records = [dict(qid=q, gold=gold[q], **{c: dict(answer=per_q.get(q, {}).get(c, (None, "missing"))[0],
                 how=per_q.get(q, {}).get(c, (None, "missing"))[1],
                 correct=per_q.get(q, {}).get(c, (None,))[0] == gold[q]) for c in conds}) for q in range(24)]
    results = dict(
        paper="Batch Prompting: Efficient Inference with Large Language Model APIs (Cheng, Kasai, Yu, arXiv:2301.08721)",
        model="Qwen2.5-1.5B-Instruct Q4_K_M (GGUF)",
        engine="llama.cpp libllama custom runner.c (same binary as 2026-12-20..24 runs), 1 thread, n_ctx 4096",
        environment="no GPU, shared CPU, ~8 GiB RAM, local only, zero cost",
        generation="temp 0 (greedy), n_predict 48/question (std 48, batch4 192, batch6 288), 24 self-made arithmetic problems",
        collected_at=time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        aggregate=agg, records=records, raw_outputs=raw, job_stats=stats)
    json.dump(results, open(os.path.join(OUT, "results.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(agg, indent=1))
    for r in records:
        print(r["qid"], "gold", r["gold"], {c: r[c]["answer"] for c in conds}, {c: r[c]["correct"] for c in conds})
