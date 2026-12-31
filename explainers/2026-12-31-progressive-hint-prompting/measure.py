#!/usr/bin/env python3
"""PHP (Zheng et al. 2023, arXiv:2304.09797) measurement, 2026-12-31.
Stages:
  build <round>: write prompts + manifest for that round (round 1 = base CoT;
                  rounds 2..5 = PHP with hints from previous declared answers,
                  only for problems not yet stopped).
  collect: parse all rounds, aggregate into results.json + summary-auto.md.
Problems and gold answers are fixed in this file before any generation is seen.
Stopping rule (fixed in criteria.md): stop when two consecutive declared
answers match; max 5 interactions; format failure ends that problem's chain.
"""
import json, os, re, sys

OUT = os.path.dirname(os.path.abspath(__file__))
MAX_ROUND = 5

PROBLEMS = [
 ("q01", "A library has 18 shelves with 36 books on each shelf. 125 books are borrowed. How many books remain in the library?", "18*36-125", 18*36-125),
 ("q02", "Sara bought 4 packs of pencils at 260 yen each and a ruler for 340 yen. She paid with a 2000 yen bill. How much change does she receive, in yen?", "2000-(4*260+340)", 2000-(4*260+340)),
 ("q03", "A bus travels 54 kilometers per hour for 3 hours, then 68 kilometers per hour for 2 hours. How many kilometers does it travel in total?", "54*3+68*2", 54*3+68*2),
 ("q04", "A coat originally costs 12000 yen. It is discounted by 30 percent, and then a further 600 yen is taken off the discounted price. What is the final price, in yen?", "12000*0.7-600", 12000*0.7-600),
 ("q05", "Compute the sum of all integers from 1 to 80.", "80*81//2", 80*81//2),
 ("q06", "A worker earns 12 dollars per hour for the first 40 hours each week, and 1.5 times that rate for overtime hours. If she worked 47 hours this week, how much did she earn, in dollars?", "40*12+7*12*1.5", 40*12+7*12*1.5),
 ("q07", "Mia has 7 boxes with 16 cards each. She gives 25 cards to her brother and then buys 3 more boxes with 16 cards each. How many cards does she have now?", "7*16-25+3*16", 7*16-25+3*16),
 ("q08", "A tank holds 1500 liters. 40 percent of the water is drained, then 250 liters are added. How many liters are in the tank now?", "1500*0.6+250", 1500*0.6+250),
 ("q09", "Leo reads 24 pages every morning and 18 pages every evening. How many pages does he read in 21 days?", "(24+18)*21", (24+18)*21),
 ("q10", "A school has 216 students. Classes of 24 students are formed, and each class needs 4 microscopes. How many microscopes are needed in total?", "216//24*4", 216//24*4),
 ("q11", "A machine fills 360 bottles in 15 minutes at a constant speed. How many bottles does it fill in 70 minutes?", "360//15*70", 360//15*70),
 ("q12", "A baker makes 288 rolls and packs them into bags of 8 rolls each. He sells each bag for 420 yen. How much money does he earn, in yen?", "288//8*420", 288//8*420),
 ("q13", "A savings account starts with 80000 yen. Interest of 3 percent is added, then a fee of 1500 yen is charged. What is the final balance, in yen?", "80000*1.03-1500", 80000*1.03-1500),
 ("q14", "Nina collected 94 stamps. She gave some to her friend. She now has 41 stamps. How many stamps did she give to her friend?", "94-41", 94-41),
 ("q15", "Before a pipe was repaired, 1830 liters of water had leaked. In total, 5125 liters leaked before the repair was finished. How many liters leaked while the pipe was being repaired?", "5125-1830", 5125-1830),
 ("q16", "A shop sold 38 hats at 2450 yen each on Saturday, and 22 hats at 2450 yen each on Sunday. What was the total revenue for the two days, in yen?", "(38+22)*2450", (38+22)*2450),
]

BASE_TEMPLATE = """<|im_start|>user
Solve the following problem. Let's think step by step in words. You must end your reply with exactly one final line in the form: The answer is <number> (write the number only, no units, no boxed notation).

Problem: {q}<|im_end|>
<|im_start|>assistant
"""

PHP_TEMPLATE = """<|im_start|>user
Solve the following problem. We know the Answer Hints: {hints}. With the Answer Hints: {hints}, we will answer the question. Let's think step by step in words. You must end your reply with exactly one final line in the form: The answer is <number> (write the number only, no units, no boxed notation).

Problem: {q} (Hint: The answer is near to {hints}).<|im_end|>
<|im_start|>assistant
"""

ANS_RE = re.compile(r"[Tt]he answer is\s*\$?(-?[\d,]*\.?\d+)")

def parse_answer(text):
    ms = ANS_RE.findall(text)
    if not ms:
        return None
    try:
        return float(ms[-1].replace(",", ""))
    except ValueError:
        return None

def fmt(x):
    return str(int(x)) if float(x).is_integer() else str(x)

def history(qid):
    """Declared answers for rounds 1..MAX_ROUND that exist on disk."""
    ans = []
    for r in range(1, MAX_ROUND + 1):
        of = os.path.join(OUT, "outputs", f"r{r}-{qid}.txt")
        if not os.path.exists(of):
            break
        ans.append(parse_answer(open(of).read()))
    return ans

def stopped(ans):
    if not ans:
        return False
    if ans[-1] is None:
        return True  # format failure ends chain (criteria.md)
    if len(ans) >= 2 and ans[-1] is not None and ans[-2] is not None \
            and abs(ans[-1] - ans[-2]) < 0.01:
        return True
    return len(ans) >= MAX_ROUND

def build(rnd):
    rows = []
    os.makedirs(os.path.join(OUT, "prompts"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "outputs"), exist_ok=True)
    for qid, q, expr, gold in PROBLEMS:
        if rnd == 1:
            prompt = BASE_TEMPLATE.format(q=q)
        else:
            ans = history(qid)
            if len(ans) != rnd - 1 or stopped(ans):
                continue
            hints = ", ".join(fmt(a) for a in ans)
            prompt = PHP_TEMPLATE.format(q=q, hints=hints)
        pf = os.path.join(OUT, "prompts", f"r{rnd}-{qid}.txt")
        of = os.path.join(OUT, "outputs", f"r{rnd}-{qid}.txt")
        open(pf, "w").write(prompt)
        rows.append(f"r{rnd}-{qid}\t0.0\t42\t384\t{pf}\t{of}")
    open(os.path.join(OUT, f"manifest-r{rnd}.tsv"), "w").write(
        "\n".join(rows) + ("\n" if rows else ""))
    print(f"round {rnd}: built {len(rows)} jobs")

def collect():
    results = {}
    for qid, q, expr, gold in PROBLEMS:
        rounds = []
        for r in range(1, MAX_ROUND + 1):
            of = os.path.join(OUT, "outputs", f"r{r}-{qid}.txt")
            if not os.path.exists(of):
                break
            text = open(of).read()
            declared = parse_answer(text)
            if declared is None:
                verdict, failure = False, "format"
            elif abs(declared - gold) < 0.01:
                verdict, failure = True, None
            else:
                verdict, failure = False, "content"
            rounds.append({"round": r, "declared": declared, "correct": verdict,
                           "failure": failure, "output_chars": len(text),
                           "output": text})
            if stopped([x["declared"] for x in rounds]):
                break
        base = rounds[0]
        final = rounds[-1]
        converged = (len(rounds) >= 2 and final["declared"] is not None
                     and rounds[-2]["declared"] is not None
                     and abs(final["declared"] - rounds[-2]["declared"]) < 0.01)
        results[qid] = {"question": q, "gold_expr": expr, "gold": gold,
                        "rounds": rounds, "interactions": len(rounds),
                        "converged": converged,
                        "base_correct": base["correct"],
                        "final_correct": final["correct"]}
    agg = {
        "base_correct": sum(v["base_correct"] for v in results.values()),
        "final_correct": sum(v["final_correct"] for v in results.values()),
        "total": len(results),
        "fixed_wrong_to_correct": sum(1 for v in results.values()
                                      if not v["base_correct"] and v["final_correct"]),
        "broke_correct_to_wrong": sum(1 for v in results.values()
                                      if v["base_correct"] and not v["final_correct"]),
        "mean_interactions": sum(v["interactions"] for v in results.values()) / len(results),
        "interaction_counts": [v["interactions"] for v in results.values()],
        "unconverged": [k for k, v in results.items() if not v["converged"]],
        "final_format_failures": sum(1 for v in results.values()
                                     if v["rounds"][-1]["failure"] == "format"),
        "final_content_failures": sum(1 for v in results.values()
                                      if v["rounds"][-1]["failure"] == "content"),
    }
    json.dump({"problems": results, "aggregate": agg},
              open(os.path.join(OUT, "results.json"), "w"), indent=1, ensure_ascii=False)
    lines = ["# 集計（自動生成、目視判定の追記は summary-manual.md へ）", "",
             f"- base: {agg['base_correct']}/{agg['total']} 正解",
             f"- php final: {agg['final_correct']}/{agg['total']} 正解",
             f"- 誤答→正答 {agg['fixed_wrong_to_correct']} / 正答→誤答 {agg['broke_correct_to_wrong']}",
             f"- 平均相互作用回数 {agg['mean_interactions']:.4f}（内訳 {agg['interaction_counts']}）",
             f"- 未収束 {agg['unconverged']}"]
    for qid, v in results.items():
        seq = " -> ".join(fmt(r["declared"]) if r["declared"] is not None else "形式違反"
                           for r in v["rounds"])
        lines.append(f"- {qid}（正解 {fmt(v['gold'])}）: {seq}")
    open(os.path.join(OUT, "summary-auto.md"), "w").write("\n".join(lines) + "\n")
    print(json.dumps(agg, indent=1))

if __name__ == "__main__":
    if sys.argv[1] == "build":
        build(int(sys.argv[2]))
    else:
        collect()
