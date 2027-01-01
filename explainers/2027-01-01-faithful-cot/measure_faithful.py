#!/usr/bin/env python3
"""Faithful CoT (Lyu et al. 2023, arXiv:2301.13379) measurement, 2027-01-01.
build: faithful-condition prompts (NL subquestion comments + Python, no answer).
collect: extract code, execute in restricted namespace, score vs gold; merge
with already-measured standard/cot baselines from results.json."""
import json, os, re, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measure import PROBLEMS, fmt
OUT = os.path.dirname(os.path.abspath(__file__))

EXEMPLARS = """Q: Tom has 5 boxes with 12 pens each. He gives 17 pens to Ana. How many pens does he have left?
```python
# 1. How many pens does Tom start with?
start = 5 * 12
# 2. How many pens remain after giving 17 away? (depends on 1)
answer = start - 17
```

Q: Sara reads 15 pages a day for 6 days, then 20 pages a day for 4 days. How many pages in total?
```python
# 1. How many pages in the first period?
first = 15 * 6
# 2. How many pages in the second period?
second = 20 * 4
# 3. What is the total? (depends on 1 and 2)
answer = first + second
```

Q: A farmer packs 144 eggs into cartons of 12. He sells 5 cartons. How many cartons are left?
```python
# 1. How many cartons are there at first?
cartons = 144 / 12
# 2. How many cartons remain after selling 5? (depends on 1)
answer = cartons - 5
```

Q: Ken had 200 yen. He bought 4 candies at 30 yen each. How much money is left, in yen?
```python
# 1. How much do the candies cost?
cost = 4 * 30
# 2. How much money is left? (depends on 1)
answer = 200 - cost
```"""

def prompt(q):
    return ("<|im_start|>user\nTranslate each problem into a Python program. Break it into "
            "subquestions as comments, then write code for each subquestion. The final "
            "variable must be named answer. Do not write the numeric answer itself; "
            "the program will be executed to obtain it.\n\n"
            f"{EXEMPLARS}\n\nQ: {q}<|im_end|>\n<|im_start|>assistant\n")

def build():
    rows = []
    for qid, q, expr, gold in PROBLEMS:
        pf = os.path.join(OUT, "prompts", f"faithful-{qid}.txt")
        of = os.path.join(OUT, "outputs", f"faithful-{qid}.txt")
        open(pf, "w").write(prompt(q))
        rows.append(f"faithful-{qid}\t0.0\t42\t384\t{pf}\t{of}")
    open(os.path.join(OUT, "manifest-faithful.tsv"), "w").write("\n".join(rows) + "\n")
    print(f"built {len(rows)} jobs")

def extract_code(text):
    m = re.search(r"```(?:python)?\s*\n(.*?)```", text, re.S)
    if m: return m.group(1)
    # fallback: lines that look like code/comments
    lines = [l for l in text.splitlines()
             if re.match(r"\s*(#|[A-Za-z_][A-Za-z0-9_]*\s*=)", l)]
    return "\n".join(lines) if lines else None

def run_code(code):
    ns = {"__builtins__": {}}
    exec(code, ns)  # model-generated arithmetic only; no builtins available
    if "answer" not in ns: raise ValueError("no answer variable")
    return float(ns["answer"])

def collect():
    base = json.load(open(os.path.join(OUT, "results.json")))
    results = {}
    for qid, q, expr, gold in PROBLEMS:
        text = open(os.path.join(OUT, "outputs", f"faithful-{qid}.txt")).read()
        code = extract_code(text)
        declared, error = None, None
        if code:
            try: declared = run_code(code)
            except Exception as e: error = f"{type(e).__name__}: {e}"
        else:
            error = "no code block"
        if declared is None: verdict, failure = False, "format"
        elif abs(declared - gold) < 0.01: verdict, failure = True, None
        else: verdict, failure = False, "content"
        results[qid] = {"question": q, "gold": gold, "code": code, "error": error,
                        "declared": declared, "correct": verdict, "failure": failure,
                        "output_chars": len(text), "output": text,
                        "cot_correct": base["problems"][qid]["cot"]["correct"],
                        "standard_correct": base["problems"][qid]["standard"]["correct"]}
    chars = [v["output_chars"] for v in results.values()]
    agg = {"faithful_correct": sum(v["correct"] for v in results.values()),
           "cot_correct": base["aggregate"]["cot"]["correct"],
           "standard_correct": base["aggregate"]["standard"]["correct"],
           "total": len(results),
           "format_failures": sum(v["failure"] == "format" for v in results.values()),
           "content_failures": sum(v["failure"] == "content" for v in results.values()),
           "median_chars": statistics.median(chars),
           "min_chars": min(chars), "max_chars": max(chars),
           "faithful_only_correct": [k for k, v in results.items() if v["correct"] and not v["cot_correct"]],
           "cot_only_correct": [k for k, v in results.items() if v["cot_correct"] and not v["correct"]]}
    json.dump({"problems": results, "aggregate": agg},
              open(os.path.join(OUT, "results-faithful.json"), "w"), indent=1, ensure_ascii=False)
    lines = ["# Faithful集計（自動生成）", "",
             f"- standard: {agg['standard_correct']}/{agg['total']}",
             f"- cot: {agg['cot_correct']}/{agg['total']}",
             f"- faithful: {agg['faithful_correct']}/{agg['total']} (実行不能 {agg['format_failures']} / 内容誤答 {agg['content_failures']}, 中央値{agg['median_chars']}字 {agg['min_chars']}〜{agg['max_chars']})",
             f"- faithfulのみ正解 {agg['faithful_only_correct']} / cotのみ正解 {agg['cot_only_correct']}"]
    for qid, v in results.items():
        d = fmt(v["declared"]) if v["declared"] is not None else f"実行不能({v['error']})"
        lines.append(f"- {qid}（正解 {fmt(v['gold'])}）: faithful={d}")
    open(os.path.join(OUT, "summary-faithful.md"), "w").write("\n".join(lines) + "\n")
    print(json.dumps(agg, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    build() if sys.argv[1] == "build" else collect()
