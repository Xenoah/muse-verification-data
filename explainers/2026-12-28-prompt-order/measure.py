#!/usr/bin/env python3
"""Order sensitivity (Lu et al. 2021) measurement, 2026-12-28.
Stages:
  build: write prompts + manifest for all 24 permutations of 4 fixed few-shot
         examples x 20 fixed test sentences (all fixed below, before any generation).
  collect: parse predicted label (first 'positive'/'negative' in output),
           aggregate per-permutation accuracy, predicted-label distribution,
           GlobalE-style binary entropy of the prediction distribution, and
           Spearman rank correlation between entropy and accuracy.
"""
import itertools, json, math, os, re, sys

OUT = os.path.dirname(os.path.abspath(__file__))

# Few-shot examples, fixed before generation. Index: 0=P1, 1=N1, 2=P2, 3=N2
EXAMPLES = [
    ("a dazzling, funny ride from start to finish", "positive"),
    ("dull, predictable and painfully slow", "negative"),
    ("the acting is superb and the story really grips you", "positive"),
    ("a mess of bad jokes and flat, lifeless characters", "negative"),
]

# Test sentences, fixed before generation. (tid, text, gold)
TESTS = [
    ("t01", "I loved every minute of this brilliant and moving film", "positive"),
    ("t02", "a charming, witty comedy that never stops being fun", "positive"),
    ("t03", "the performances are superb and the ending is deeply satisfying", "positive"),
    ("t04", "an exciting adventure with stunning visuals and a big heart", "positive"),
    ("t05", "this book is a page-turner, I could not put it down", "positive"),
    ("t06", "the headphones sound fantastic and feel great to wear", "positive"),
    ("t07", "a delightful restaurant with fresh food and kind staff", "positive"),
    ("t08", "the game is polished, generous and a joy to play", "positive"),
    ("t09", "a beautiful, uplifting album I keep coming back to", "positive"),
    ("t10", "smart, funny and original, easily the best show this year", "positive"),
    ("t11", "I was bored from the first scene to the last", "negative"),
    ("t12", "a tedious, predictable plot with wooden acting", "negative"),
    ("t13", "the jokes fall flat and the characters are unlikeable", "negative"),
    ("t14", "this book drags on and on with no payoff", "negative"),
    ("t15", "the headphones sound muddy and hurt my ears", "negative"),
    ("t16", "cold food, slow service and a noisy, dirty room", "negative"),
    ("t17", "the game is buggy, repetitive and frustrating", "negative"),
    ("t18", "a forgettable album with weak songs and dull production", "negative"),
    ("t19", "poorly written, confusing and a waste of time", "negative"),
    ("t20", "the worst sequel imaginable, lazy in every way", "negative"),
]

TEMPLATE = """<|im_start|>user
Read the example reviews and their sentiments, then classify the last review. Answer with exactly one word: positive or negative.

{examples}
Review: {test}
Sentiment:<|im_end|>
<|im_start|>assistant
"""

def perm_name(perm):
    return "".join(str(i) for i in perm)

def build():
    rows = []
    os.makedirs(os.path.join(OUT, "prompts"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "outputs"), exist_ok=True)
    perms = list(itertools.permutations(range(4)))
    for perm in perms:
        ex = "\n\n".join(
            f"Review: {EXAMPLES[i][0]}\nSentiment: {EXAMPLES[i][1]}" for i in perm
        )
        for tid, text, gold in TESTS:
            name = f"perm{perm_name(perm)}-{tid}"
            pf = os.path.join(OUT, "prompts", f"{name}.txt")
            of = os.path.join(OUT, "outputs", f"{name}.txt")
            open(pf, "w").write(TEMPLATE.format(examples=ex, test=text))
            rows.append(f"{name}\t0.0\t42\t16\t{pf}\t{of}")
    open(os.path.join(OUT, "manifest.tsv"), "w").write("\n".join(rows) + "\n")
    json.dump(
        {"examples": EXAMPLES, "tests": [{"tid": t, "text": x, "gold": g} for t, x, g in TESTS],
         "permutations": [perm_name(p) for p in perms]},
        open(os.path.join(OUT, "jobs.json"), "w"), ensure_ascii=False, indent=1)
    print("built", len(rows), "jobs")

def parse_pred(text):
    low = text.lower()
    mp = low.find("positive")
    mn = low.find("negative")
    if mp == -1 and mn == -1:
        return None
    if mn == -1 or (mp != -1 and mp < mn):
        return "positive"
    return "negative"

def spearman(xs, ys):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg = (i + j) / 2.0 + 1
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r
    rx, ry = ranks(xs), ranks(ys)
    n = len(xs)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den if den else 0.0

def collect():
    perms = [perm_name(p) for p in itertools.permutations(range(4))]
    per_perm = {}
    raw = []
    for pname in perms:
        correct = 0
        npos = 0
        nviol = 0
        details = []
        for tid, text, gold in TESTS:
            out = open(os.path.join(OUT, "outputs", f"perm{pname}-{tid}.txt")).read()
            pred = parse_pred(out)
            if pred is None:
                nviol += 1
            if pred == "positive":
                npos += 1
            ok = pred == gold
            correct += ok
            details.append({"tid": tid, "gold": gold, "pred": pred, "correct": ok, "output": out})
            raw.append({"perm": pname, "tid": tid, "gold": gold, "pred": pred, "correct": ok, "output": out})
        p = npos / len(TESTS)
        ent = 0.0 if p in (0.0, 1.0) else -(p * math.log2(p) + (1 - p) * math.log2(1 - p))
        per_perm[pname] = {"accuracy": correct / len(TESTS), "correct": correct, "n": len(TESTS),
                           "pred_positive": npos, "format_violations": nviol,
                           "global_entropy_bits": round(ent, 4), "details": details}
    accs = {k: v["accuracy"] for k, v in per_perm.items()}
    best = max(accs, key=accs.get)
    worst = min(accs, key=accs.get)
    vals = sorted(accs.values())
    mean = sum(vals) / len(vals)
    median = (vals[11] + vals[12]) / 2
    rho = spearman([per_perm[k]["global_entropy_bits"] for k in perms], [accs[k] for k in perms])
    summary = {"best_perm": best, "best_acc": accs[best], "worst_perm": worst, "worst_acc": accs[worst],
               "spread_points": round((accs[best] - accs[worst]) * 100, 1),
               "mean_acc": round(mean, 4), "median_acc": median,
               "spearman_entropy_accuracy": round(rho, 4),
               "criterion_spread_ge_20pt": (accs[best] - accs[worst]) >= 0.20}
    json.dump({"per_perm": per_perm, "summary": summary}, open(os.path.join(OUT, "results.json"), "w"),
              ensure_ascii=False, indent=1)
    json.dump(raw, open(os.path.join(OUT, "raw.json"), "w"), ensure_ascii=False, indent=1)
    lines = ["# 集計 2026-12-28（順序感度、Lu et al. 2021）", ""]
    lines.append(f"- 最良順序 {best}: {accs[best]*100:.0f}% / 最悪順序 {worst}: {accs[worst]*100:.0f}% / 差 {summary['spread_points']} ポイント")
    lines.append(f"- 24順序の平均 {mean*100:.1f}%、中央値 {median*100:.1f}%、最小 {vals[0]*100:.0f}%、最大 {vals[-1]*100:.0f}%")
    lines.append(f"- GlobalE簡易版（予測分布エントロピー）と正答率のスピアマン相関: {rho:.3f}")
    lines.append(f"- 事前基準（差20ポイント以上）: {'満たす' if summary['criterion_spread_ge_20pt'] else '満たさない'}")
    lines.append("")
    lines.append("| 順序 | 正答 | 正答率 | positive予測数 | 形式違反 | エントロピー(bit) |")
    lines.append("|---|---|---|---|---|---|")
    for k in perms:
        v = per_perm[k]
        lines.append(f"| {k} | {v['correct']}/20 | {v['accuracy']*100:.0f}% | {v['pred_positive']} | {v['format_violations']} | {v['global_entropy_bits']} |")
    open(os.path.join(OUT, "summary.md"), "w").write("\n".join(lines) + "\n")
    print(json.dumps(summary, ensure_ascii=False))

if __name__ == "__main__":
    {"build": build, "collect": collect}[sys.argv[1]]()
