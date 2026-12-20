#!/usr/bin/env python3
"""Aggregate results.json: per task/condition/seed, paired comparisons, failure classes."""
import json, os, statistics
from collections import Counter
import measure as M

R = json.load(open(os.path.join(M.OUT, "results.json")))
recs = R["records"]
def sub(t, c): return sorted([r for r in recs if r["task"] == t and r["condition"] == c], key=lambda r: r["id"])
def score(t, c):
    s = sub(t, c); return sum(r["correct"] for r in s), len(s)

lines = []
def p(s=""): lines.append(s); print(s)

p(f"records {len(recs)} missing {R['missing']}")
p(f"model {R['model']} | {R['generation']} | collected {R['collected_at']}")
for task in M.TASKS:
    labs = M.TASKS[task]["labels"]
    p(f"\n== {task} (labels {labs}, 24 tests, 12/class, k=8) ==")
    p(f"{'condition':18} {'score':>7} {'%':>6}  per-class            pred-dist            fmt content clean1w demosOK")
    for c in M.CONDITIONS:
        s = sub(task, c); k, n = score(task, c)
        if not s: p(f"{c:18}  (no records)"); continue
        pc = {l: f"{sum(r['correct'] for r in s if r['gold']==l)}/{sum(1 for r in s if r['gold']==l)}" for l in labs}
        pd = Counter(r["pred"] for r in s)
        meta = M.demo_labels(task, c)[1]
        p(f"{c:18} {k:>3}/{n:<3} {100*k/n:5.1f}  {str(pc):22} {str(dict(pd)):20} "
          f"{sum(r['failure']=='format_violation' for r in s):3} {sum(r['failure']=='content_error' for r in s):7} "
          f"{sum(r['clean_one_word'] for r in s):7} {meta.get('demos_accidentally_correct','-')}")
    b = [score(task, f"B_random_s{s}")[0] for s in M.RANDOM_SEEDS if sub(task, f"B_random_s{s}")]
    if b:
        a = score(task, "A_correct")[0]
        p(f"B random 3 seeds: {b} /24  median {statistics.median(b)}  mean {statistics.mean(b):.2f}  "
          f"min-max {min(b)}-{max(b)}  | A={a}  A-medianB={a-statistics.median(b):+.1f} items "
          f"({(a-statistics.median(b))*100/24:+.1f} pts)  A-meanB={a-statistics.mean(b):+.2f} items ({(a-statistics.mean(b))*100/24:+.1f} pts)")
    p("\npaired vs A_correct (only-A-correct / only-other-correct / both / neither):")
    A = {r["id"]: r for r in sub(task, "A_correct")}
    for c in M.CONDITIONS[1:]:
        s = sub(task, c)
        if not s or not A: continue
        oa = [r["id"] for r in s if A[r["id"]]["correct"] and not r["correct"]]
        oo = [r["id"] for r in s if r["correct"] and not A[r["id"]]["correct"]]
        both = sum(1 for r in s if r["correct"] and A[r["id"]]["correct"])
        p(f"  {c:18} onlyA {len(oa)} {oa}  onlyOther {len(oo)} {oo}  both {both}  neither {len(s)-len(oa)-len(oo)-both}")
    p("\nprediction agreement with A_correct (same label, regardless of gold):")
    for c in M.CONDITIONS[1:]:
        s = sub(task, c)
        if s and A: p(f"  {c:18} {sum(1 for r in s if r['pred']==A[r['id']]['pred'])}/{len(s)}")
    p("\nper-item table (id gold | " + " ".join(c[:12] for c in M.CONDITIONS) + "):")
    for i in range(1, 25):
        row = []
        gold = M.TASKS[task]["tests"][i-1][1]
        for c in M.CONDITIONS:
            r = [x for x in sub(task, c) if x["id"] == i]
            row.append(("-" if not r else ("o" if r[0]["correct"] else ("F" if r[0]["pred"] is None else "x")) + f"({r[0]['pred']})") if r else "-")
        p(f"  {i:2} {gold:9} {M.TASKS[task]['tests'][i-1][0][:52]:54} " + " ".join(f"{x:13}" for x in row))
    p("\nfailures (all, for visual check):")
    for c in M.CONDITIONS:
        for r in sub(task, c):
            if not r["correct"]:
                p(f"  [{c} #{r['id']} {r['failure']}] gold={r['gold']} pred={r['pred']} raw={r['raw_output']!r} :: {r['input']}")
    p("\nnon-clean outputs (more than one word):")
    nc = [r for r in recs if r["task"] == task and not r["clean_one_word"]]
    p(f"  {len(nc)} of {sum(1 for r in recs if r['task']==task)}")
    for r in nc[:20]: p(f"  [{r['condition']} #{r['id']}] raw={r['raw_output']!r}")

secs = [r["seconds"] for r in recs]
if secs: p(f"\ntiming: total job seconds {sum(secs):.0f}, median {statistics.median(secs):.1f}s/job, "
           f"gen_tokens median {statistics.median([r['gen_tokens'] for r in recs])}, stops {dict(Counter(r['stop'] for r in recs))}")
open(os.path.join(M.OUT, "analysis.txt"), "w").write("\n".join(lines) + "\n")
