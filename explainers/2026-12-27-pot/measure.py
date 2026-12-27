#!/usr/bin/env python3
"""PoT (Chen et al. 2022) measurement, 2026-12-27.
Stages:
  build: write prompts + manifest for CoT and PoT conditions (problems fixed below, before any generation).
  collect: parse CoT declared answers; extract and execute PoT programs in a restricted sandbox; aggregate.
Problems and gold answers are fixed in this file before any generation is seen. Gold is computed from the stated expression.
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
 ("q06", "A factory produces 1,250 bottles per day. How many bottles does it produce in 26 days?", "1250*26", 1250*26),
 ("q07", "Tom has 5 bags with 14 marbles each. He gives 9 marbles to his sister and then buys 2 more bags with 14 marbles each. How many marbles does he have now?", "5*14-9+2*14", 5*14-9+2*14),
 ("q08", "A rectangle garden is 23 meters long and 17 meters wide. What is its area in square meters?", "23*17", 23*17),
 ("q09", "A class has 32 students. 75 percent of them passed a test. How many students passed?", "32*0.75", 32*0.75),
 ("q10", "Sara reads 18 pages per day. Her book has 414 pages. How many days does she need to finish the book?", "414//18", 414//18),
 ("q11", "A shop sold 47 shirts at 1,980 yen each in one day. What was the total revenue, in yen?", "47*1980", 47*1980),
 ("q12", "Compute the sum of all integers from 1 to 100.", "100*101//2", 100*101//2),
 ("q13", "A tank holds 960 liters. 35 percent of the water is drained, then 120 liters are added. How many liters are in the tank now?", "960*0.65+120", 960*0.65+120),
 ("q14", "Ken runs 3.5 kilometers every morning and 2.5 kilometers every evening. How many kilometers does he run in 14 days?", "(3.5+2.5)*14", (3.5+2.5)*14),
 ("q15", "A company has 128 employees. Teams of 8 people are formed, and each team needs 3 laptops. How many laptops are needed in total?", "128//8*3", 128//8*3),
 ("q16", "The price of a stock rises from 240 yen by 15 percent. What is the new price, in yen?", "240*1.15", 240*1.15),
 ("q17", "A printer prints 240 pages in 12 minutes at a constant speed. How many pages does it print in 45 minutes?", "240//12*45", 240//12*45),
 ("q18", "Compute 37 multiplied by 48, then subtract 259 from the result. What is the final number?", "37*48-259", 37*48-259),
 ("q19", "A farmer collects 216 eggs and packs them into cartons of 12 eggs each. He sells each carton for 350 yen. How much money does he earn, in yen?", "216//12*350", 216//12*350),
 ("q20", "A savings account starts with 50,000 yen. Interest of 2 percent is added, then a fee of 1,200 yen is charged. What is the final balance, in yen?", "50000*1.02-1200", 50000*1.02-1200),
]

COT_TEMPLATE = """<|im_start|>user
Solve the problem step by step in words, doing the arithmetic yourself, then finish with the line 'The answer is <number>'.

Problem: {q}<|im_end|>
<|im_start|>assistant
"""

POT_TEMPLATE = """<|im_start|>user
Solve the problem by writing a Python program. Use meaningful variable names, take several steps, assign the final answer to a variable named ans, and end the program with print(ans). Output only the Python program, with no explanation.

Problem: {q}<|im_end|>
<|im_start|>assistant
"""

def build():
    rows = []
    os.makedirs(os.path.join(OUT, "prompts"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "outputs"), exist_ok=True)
    for qid, q, expr, gold in PROBLEMS:
        for cond, tmpl in (("cot", COT_TEMPLATE), ("pot", POT_TEMPLATE)):
            pf = os.path.join(OUT, "prompts", f"{cond}-{qid}.txt")
            of = os.path.join(OUT, "outputs", f"{cond}-{qid}.txt")
            open(pf, "w").write(tmpl.format(q=q))
            rows.append(f"{cond}-{qid}\t0.0\t42\t192\t{pf}\t{of}")
    open(os.path.join(OUT, "manifest.tsv"), "w").write("\n".join(rows) + "\n")
    json.dump([{"qid": qid, "question": q, "expr": e, "gold": g} for qid, q, e, g in PROBLEMS],
              open(os.path.join(OUT, "jobs.json"), "w"), ensure_ascii=False, indent=1)
    print("built", len(rows), "jobs")

SAFE_BUILTINS = {"range": range, "sum": sum, "abs": abs, "min": min, "max": max, "round": round, "int": int, "float": float, "len": len, "print": None}

def extract_code(text):
    m = re.search(r"```(?:python)?\s*(.*?)```", text, re.S)
    code = m.group(1) if m else text
    # cut at im_end marker if present
    code = code.split("<|im_end|>")[0]
    return code.strip()

def run_code(code):
    if "import" in code:
        return None, "import-forbidden"
    lines = []
    def fake_print(*args):
        lines.append(" ".join(str(a) for a in args))
    env = {"__builtins__": dict(SAFE_BUILTINS, print=fake_print)}
    try:
        exec(compile(code, "<pot>", "exec"), env)
    except Exception as e:
        return None, f"exec-error: {type(e).__name__}: {e}"
    if lines:
        try:
            return float(lines[-1]), None
        except ValueError:
            return None, f"non-numeric-output: {lines[-1][:80]}"
    if "ans" in env:
        try:
            return float(env["ans"]), None
        except (TypeError, ValueError):
            return None, "ans-non-numeric"
    return None, "no-output"

def num_eq(a, gold):
    if a is None:
        return False
    return abs(round(float(a), 2) - round(float(gold), 2)) < 1e-9

def collect():
    results = []
    for qid, q, expr, gold in PROBLEMS:
        row = {"qid": qid, "question": q, "expr": expr, "gold": gold}
        # CoT
        cot_text = open(os.path.join(OUT, "outputs", f"cot-{qid}.txt")).read()
        m = re.search(r"The answer is\s*\$?(-?[\d,]+(?:\.\d+)?)", cot_text)
        cot_declared = None
        if m:
            cot_declared = float(m.group(1).replace(",", ""))
        row["cot_output"] = cot_text
        row["cot_declared"] = cot_declared
        row["cot_format_violation"] = cot_declared is None
        row["cot_correct"] = num_eq(cot_declared, gold)
        # PoT
        pot_text = open(os.path.join(OUT, "outputs", f"pot-{qid}.txt")).read()
        code = extract_code(pot_text)
        val, err = run_code(code)
        row["pot_output"] = pot_text
        row["pot_code"] = code
        row["pot_exec_error"] = err
        row["pot_value"] = val
        row["pot_correct"] = num_eq(val, gold)
        results.append(row)
    json.dump(results, open(os.path.join(OUT, "results.json"), "w"), ensure_ascii=False, indent=1)
    cot_ok = sum(r["cot_correct"] for r in results)
    pot_ok = sum(r["pot_correct"] for r in results)
    cot_fv = sum(r["cot_format_violation"] for r in results)
    pot_err = sum(1 for r in results if r["pot_exec_error"])
    lines = [f"# 実測サマリ 2026-12-27（PoT、Chen et al. 2022）", "",
             f"- 正答率: CoT {cot_ok}/20、PoT {pot_ok}/20。",
             f"- CoT回答形式違反（宣言なし）: {cot_fv}件。",
             f"- PoT実行エラー／コード抽出不能: {pot_err}件。内訳: " + ", ".join(f"{r['qid']}:{r['pot_exec_error']}" for r in results if r["pot_exec_error"])]
    open(os.path.join(OUT, "summary.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))

if __name__ == "__main__":
    {"build": build, "collect": collect}[sys.argv[1]]()
