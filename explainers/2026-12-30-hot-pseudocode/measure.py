#!/usr/bin/env python3
"""HoT (Lei & Deng 2023, arXiv:2305.11461v1) measurement, 2026-12-30.
Stages:
  build:   write prompts + manifest for 4 conditions (problems fixed below, before any generation).
  collect: parse declared answers, classify failures, aggregate into results.json + summary.md.
Problems and gold answers are fixed in this file before any generation is seen.
"""
import json, os, re, sys

OUT = os.path.dirname(os.path.abspath(__file__))

# (qid, question, gold_expression, gold_value)
PROBLEMS = [
 ("q01", "A warehouse stores 24 boxes on each shelf and has 17 shelves. 58 boxes are shipped out in the morning. How many boxes remain?", "24*17-58", 24*17-58),
 ("q02", "Maria bought 3 notebooks at 450 yen each and 2 pens at 180 yen each. She paid with a 2000 yen bill. How much change does she receive, in yen?", "2000-(3*450+2*180)", 2000-(3*450+2*180)),
 ("q03", "A train travels 86 kilometers per hour for 4 hours, then 72 kilometers per hour for 3 hours. How many kilometers does it travel in total?", "86*4+72*3", 86*4+72*3),
 ("q04", "A jacket originally costs 8000 yen. It is discounted by 25 percent, and then a further 500 yen is taken off the discounted price. What is the final price, in yen?", "8000*0.75-500", 8000*0.75-500),
 ("q05", "Compute the sum of all integers from 1 to 60.", "60*61//2", 60*61//2),
 ("q06", "Eliza's rate per hour for the first 40 hours she works each week is 10 dollars. She also receives overtime pay of 1.2 times her regular hourly rate. If Eliza worked for 45 hours this week, how much are her earnings for this week, in dollars?", "40*10+5*10*1.2", 40*10+5*10*1.2),
 ("q07", "Tom has 5 bags with 14 marbles each. He gives 9 marbles to his sister and then buys 2 more bags with 14 marbles each. How many marbles does he have now?", "5*14-9+2*14", 5*14-9+2*14),
 ("q08", "A tank holds 960 liters. 35 percent of the water is drained, then 120 liters are added. How many liters are in the tank now?", "960*0.65+120", 960*0.65+120),
 ("q09", "Ken runs 3.5 kilometers every morning and 2.5 kilometers every evening. How many kilometers does he run in 14 days?", "(3.5+2.5)*14", (3.5+2.5)*14),
 ("q10", "A company has 128 employees. Teams of 8 people are formed, and each team needs 3 laptops. How many laptops are needed in total?", "128//8*3", 128//8*3),
 ("q11", "A printer prints 240 pages in 12 minutes at a constant speed. How many pages does it print in 45 minutes?", "240//12*45", 240//12*45),
 ("q12", "A farmer collects 216 eggs and packs them into cartons of 12 eggs each. He sells each carton for 350 yen. How much money does he earn, in yen?", "216//12*350", 216//12*350),
 ("q13", "A savings account starts with 50000 yen. Interest of 2 percent is added, then a fee of 1200 yen is charged. What is the final balance, in yen?", "50000*1.02-1200", 50000*1.02-1200),
 ("q14", "Joan found 70 seashells on the beach. She gave Sam some of her seashells. She now has 27 seashells. How many seashells did she give to Sam?", "70-27", 70-27),
 ("q15", "Before engineers started to fix a broken oil pipe, 2475 gallons of oil had leaked into the water. A total of 6206 gallons of oil leaked before the pipe was fixed. How many gallons of oil leaked while the engineers were fixing the pipe?", "6206-2475", 6206-2475),
 ("q16", "A shop sold 47 shirts at 1980 yen each in one day, and 13 shirts at 1980 yen each the next day. What was the total revenue for the two days, in yen?", "(47+13)*1980", (47+13)*1980),
]

PLAIN_TEMPLATE = """<|im_start|>user
Answer the following problem with a single number. Output only one line in the form: The answer is <number>

Problem: {q}<|im_end|>
<|im_start|>assistant
"""

ZSCOT_TEMPLATE = """<|im_start|>user
Solve the following problem. Let's think step by step in words, then finish with the line: The answer is <number>

Problem: {q}<|im_end|>
<|im_start|>assistant
"""

HOT_TEMPLATE = """<|im_start|>user
Solve the following problem using these hints, in order:
Hints:
1. Break the question into five step-by-step sub-questions.
2. Answer the sub-questions in pseudocode and calculate the answer from the pseudocode.
3. Give the final answer as a numeral, in the form: The answer is <number>

Problem: {q}<|im_end|>
<|im_start|>assistant
"""

HOTNOPC_TEMPLATE = """<|im_start|>user
Solve the following problem using these hints, in order:
Hints:
1. Break the question into five step-by-step sub-questions.
2. Answer the sub-questions in plain words (do not use pseudocode or code) and calculate the answer.
3. Give the final answer as a numeral, in the form: The answer is <number>

Problem: {q}<|im_end|>
<|im_start|>assistant
"""

CONDS = [("plain", PLAIN_TEMPLATE, 128), ("zscot", ZSCOT_TEMPLATE, 384),
         ("hot", HOT_TEMPLATE, 512), ("hotnopc", HOTNOPC_TEMPLATE, 512)]

def build():
    rows = []
    os.makedirs(os.path.join(OUT, "prompts"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "outputs"), exist_ok=True)
    for qid, q, expr, gold in PROBLEMS:
        for cond, tmpl, nmax in CONDS:
            pf = os.path.join(OUT, "prompts", f"{cond}-{qid}.txt")
            of = os.path.join(OUT, "outputs", f"{cond}-{qid}.txt")
            open(pf, "w").write(tmpl.format(q=q))
            rows.append(f"{cond}-{qid}\t0.0\t42\t{nmax}\t{pf}\t{of}")
    open(os.path.join(OUT, "manifest.tsv"), "w").write("\n".join(rows) + "\n")
    print(f"built {len(rows)} jobs")

ANS_RE = re.compile(r"[Tt]he answer is\s*\$?(-?[\d,]*\.?\d+)")

def parse_answer(text):
    ms = ANS_RE.findall(text)
    if not ms:
        return None
    try:
        return float(ms[-1].replace(",", ""))
    except ValueError:
        return None

def collect():
    results = {}
    for qid, q, expr, gold in PROBLEMS:
        results[qid] = {"question": q, "gold_expr": expr, "gold": gold, "conds": {}}
        for cond, tmpl, nmax in CONDS:
            of = os.path.join(OUT, "outputs", f"{cond}-{qid}.txt")
            text = open(of).read() if os.path.exists(of) else ""
            declared = parse_answer(text)
            if declared is None:
                verdict, failure = False, "format"
            elif abs(declared - gold) < 0.01:
                verdict, failure = True, None
            else:
                verdict, failure = False, "content"
            results[qid]["conds"][cond] = {
                "declared": declared, "correct": verdict, "failure": failure,
                "output_chars": len(text), "output": text}
    agg = {}
    for cond, tmpl, nmax in CONDS:
        cs = [results[q]["conds"][cond] for q, *_ in PROBLEMS]
        agg[cond] = {
            "correct": sum(c["correct"] for c in cs), "total": len(cs),
            "format_failures": sum(c["failure"] == "format" for c in cs),
            "content_failures": sum(c["failure"] == "content" for c in cs)}
    json.dump({"problems": results, "aggregate": agg},
              open(os.path.join(OUT, "results.json"), "w"), indent=1, ensure_ascii=False)
    lines = ["# 集計（自動生成、目視判定の追記は summary-manual.md へ）", ""]
    for cond, a in agg.items():
        lines.append(f"- {cond}: {a['correct']}/{a['total']} 正解 / 形式違反 {a['format_failures']} / 内容誤答 {a['content_failures']}")
    open(os.path.join(OUT, "summary-auto.md"), "w").write("\n".join(lines) + "\n")
    print(json.dumps(agg, indent=1))

if __name__ == "__main__":
    {"build": build, "collect": collect}[sys.argv[1]]()
