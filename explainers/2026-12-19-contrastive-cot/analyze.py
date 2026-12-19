#!/usr/bin/env python3
import json, os, statistics
from collections import Counter, defaultdict
D=os.path.dirname(os.path.abspath(__file__))
r=json.load(open(os.path.join(D,"results.json")))
g=r["greedy"]
conds=["A_cot","B_contrastive","C_eight_correct"]
def ok(x): return x.get("correct_content", x["correct_strict"])
for c in conds:
    s=[x for x in g if x["condition"]==c]
    if not s: continue
    print(c, f"strict {sum(x['correct_strict'] for x in s)}/{len(s)}",
          f"content {sum(ok(x) for x in s)}/{len(s)}",
          "wrong_expl", sum(x['wrote_wrong_explanation'] for x in s),
          "n_predict", sum(1 for x in s if x['stop']=='n_predict'),
          "gen_med", statistics.median(x['gen_tokens'] for x in s),
          "gen_range", (min(x['gen_tokens'] for x in s),max(x['gen_tokens'] for x in s)),
          "prompt_tok_avg", round(sum(x['prompt_tokens'] for x in s)/len(s),1),
          "sec_med", round(statistics.median(x['seconds'] for x in s),1))
by={(x["condition"],x["id"]):x for x in g}
for pid in sorted({x["id"] for x in g}):
    row=[]
    for c in conds:
        x=by.get((c,pid))
        if not x: row.append("-"); continue
        p=x.get("pred_content",x["pred_strict"])
        row.append("○" if ok(x) else f"×({x['gold']}→{p})")
    print(pid, *row, by[(conds[0],pid)]["trap"] if (conds[0],pid) in by else "")
for a,b in [("B_contrastive","A_cot"),("B_contrastive","C_eight_correct"),("C_eight_correct","A_cot")]:
    only_a=[p for p in range(1,19) if (a,p) in by and (b,p) in by and ok(by[(a,p)]) and not ok(by[(b,p)])]
    only_b=[p for p in range(1,19) if (a,p) in by and (b,p) in by and ok(by[(b,p)]) and not ok(by[(a,p)])]
    print(f"{a} only {only_a} ; {b} only {only_b}")
s=r["samples"]
if s:
    for c in ["A_cot","B_contrastive"]:
        sub=[x for x in s if x["condition"]==c]
        print(c,"samples",f"{sum(ok(x) for x in sub)}/{len(sub)}","wrong_expl",sum(x['wrote_wrong_explanation'] for x in sub))
        for pid in sorted({x["id"] for x in sub}):
            ps=[x.get("pred_content",x["pred_strict"]) for x in sorted([y for y in sub if y["id"]==pid],key=lambda y:y["sample"])]
            gold=[x["gold"] for x in sub if x["id"]==pid][0]
            cnt=Counter([p for p in ps if p is not None])
            top=cnt.most_common()
            print(" ",pid,"gold",gold,"preds",ps,"vote",top[0] if top else None,
                  "tie", len(top)>1 and top[0][1]==top[1][1])
