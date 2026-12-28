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
    ("u01", "the plot is predictable, but the performances are so charming I did not mind at all", "positive"),
    ("u02", "it starts slowly, yet by the end I was completely hooked", "positive"),
    ("u03", "not a masterpiece, but a warm and funny way to spend an evening", "positive"),
    ("u04", "the sequel is messier than the original, though twice as fun", "positive"),
    ("u05", "some songs are weak, but the best tracks are absolutely glorious", "positive"),
    ("u06", "the rooms are small, yet the staff made us feel completely at home", "positive"),
    ("u07", "it is expensive, but worth every penny for the sound quality", "positive"),
    ("u08", "the controls take practice, but once they click the game is a delight", "positive"),
    ("u09", "a familiar story, told with such energy that it feels fresh", "positive"),
    ("u10", "far from perfect, but I kept thinking about it for days", "positive"),
    ("u11", "the acting is fine, but the script is so dull that nothing can save it", "negative"),
    ("u12", "it looks gorgeous, yet I checked my watch every ten minutes", "negative"),
    ("u13", "not terrible, just completely forgettable in every way", "negative"),
    ("u14", "cheaper than rivals, but the sound is thin and the fit is awful", "negative"),
    ("u15", "a few good jokes buried in two hours of tedium", "negative"),
    ("u16", "the food was decent, but we waited an hour and the staff were rude", "negative"),
    ("u17", "the premise is clever, though the execution is a chaotic mess", "negative"),
    ("u18", "short, which is lucky, because there is almost nothing to enjoy", "negative"),
    ("u19", "fans may forgive the bugs, but I found it nearly unplayable", "negative"),
    ("u20", "it tries to be profound and ends up merely pretentious", "negative"),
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
    os.makedirs(os.path.join(OUT, "prompts2"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "outputs2"), exist_ok=True)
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
    open(os.path.join(OUT, "manifest_v2.tsv"), "w").write("\n".join(rows) + "\n")
    json.dump(
        {"examples": EXAMPLES, "tests": [{"tid": t, "text": x, "gold": g} for t, x, g in TESTS],
         "permutations": [perm_name(p) for p in perms]},
        open(os.path.join(OUT, "jobs_v2.json"), "w"), ensure_ascii=False, indent=1)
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
    json.dump({"per_perm": per_perm, "summary": summary}, open(os.path.join(OUT, "results_v2.json"), "w"),
              ensure_ascii=False, indent=1)
    json.dump(raw, open(os.path.join(OUT, "raw_v2.json"), "w"), ensure_ascii=False, indent=1)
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
    open(os.path.join(OUT, "summary_v2.md"), "w").write("\n".join(lines) + "\n")
    print(json.dumps(summary, ensure_ascii=False))

if __name__ == "__main__":
    {"build": build, "collect": collect}[sys.argv[1]]()
