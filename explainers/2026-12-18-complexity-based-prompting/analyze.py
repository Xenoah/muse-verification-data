#!/usr/bin/env python3
"""Two scorings, both kept.

1. strict: the pre-registered rule, last "The answer is X" only.
2. content: the final value the output actually states, added AFTER seeing that
   this instruction-tuned model usually ends with a natural sentence
   ("Therefore, Dana runs a total of 15 kilometers...") instead of copying the
   examples' answer line. Under the strict rule B scores 3/18 while stating the
   right final value in most of the rest, so the strict number measures answer-line
   mimicry, not reasoning. The content values below were read by eye from each
   output's final sentence (None = generation hit the token cap before stating one).
   Failure classification was also done by eye: no output contradicted its own
   derivation, so every wrong final value is a content error.
"""
import json, os, statistics
from collections import Counter

OUT = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(OUT, "results.json")))

FINAL = {  # only the outputs the strict regex could not read
 "A_simple-03":121,"A_simple-08":42,"A_simple-14":60,
 "B_complex-03":121,"B_complex-04":10,"B_complex-05":24,"B_complex-06":29,
 "B_complex-07":950,"B_complex-08":42,"B_complex-09":495,"B_complex-10":15,
 "B_complex-12":74,"B_complex-13":25,   # derived "Total time = 25 minutes", closing sentence hit the token cap
 "B_complex-14":60,"B_complex-15":868,"B_complex-16":48,"B_complex-17":4,"B_complex-18":13,
 "C_many_simple-01":54,"C_many_simple-03":121,"C_many_simple-08":42,
 "C_many_simple-11":910,"C_many_simple-14":72,"C_many_simple-18":13,
 "vote-01-s0":66,"vote-01-s1":66,"vote-01-s2":66,"vote-01-s3":54,"vote-01-s4":54,"vote-01-s5":66,
 "vote-03-s0":121,"vote-03-s1":121,"vote-03-s2":121,"vote-03-s3":121,"vote-03-s4":121,"vote-03-s5":121,
 "vote-04-s3":6,"vote-04-s4":None,"vote-04-s5":11,
 "vote-06-s2":29,"vote-06-s4":29,"vote-06-s5":29,
 "vote-09-s0":495,"vote-09-s1":495,"vote-09-s2":495,"vote-09-s3":495,"vote-09-s4":495,"vote-09-s5":495,
 "vote-13-s1":25,"vote-13-s2":None,"vote-13-s3":None,
 "vote-15-s0":844,"vote-15-s1":844,"vote-15-s2":868,"vote-15-s3":868,"vote-15-s4":868,"vote-15-s5":None,
}

for r in d["greedy"] + d["voting_samples"]:
    r["strict_pred"] = r["pred"]; r["strict_correct"] = r["correct"]
    r["final_value"] = r["pred"] if r["pred"] is not None else FINAL[r["name"]]
    r["content_correct"] = r["final_value"] == r["gold"]
    r["answer_line"] = r["pred"] is not None
    r["error_type"] = (None if r["content_correct"]
                       else "format_no_final_value" if r["final_value"] is None else "content")

summary = {}
for cond in ("A_simple","B_complex","C_many_simple"):
    sub = sorted([r for r in d["greedy"] if r["condition"]==cond], key=lambda r:r["id"])
    steps = [r["output_steps"] for r in sub]
    summary[cond] = {
      "content_correct": f"{sum(r['content_correct'] for r in sub)}/{len(sub)}",
      "strict_correct": f"{sum(r['strict_correct'] for r in sub)}/{len(sub)}",
      "answer_line_present": f"{sum(r['answer_line'] for r in sub)}/{len(sub)}",
      "avg_output_steps": round(statistics.mean(steps),2),
      "output_steps_range": [min(steps),max(steps)],
      "output_steps_by_id": steps,
      "avg_gen_tokens": round(statistics.mean(r["gen_tokens"] for r in sub),1),
      "wrong_ids": [r["id"] for r in sub if not r["content_correct"]],
      "failures": {str(r["id"]): [r["gold"], r["final_value"], r["error_type"]]
                   for r in sub if not r["content_correct"]},
    }
# paired comparison
by = {(r["condition"],r["id"]): r for r in d["greedy"]}
for x,y in (("B_complex","A_simple"),("B_complex","C_many_simple"),("C_many_simple","A_simple")):
    summary[f"{x}_vs_{y}"] = {
      "only_first_correct": [i for i in range(1,19) if by[(x,i)]["content_correct"] and not by[(y,i)]["content_correct"]],
      "only_second_correct": [i for i in range(1,19) if by[(y,i)]["content_correct"] and not by[(x,i)]["content_correct"]],
    }

def vote(samples):
    vals = [s["final_value"] for s in samples if s["final_value"] is not None]
    if not vals: return None, False
    c = Counter(vals); top = max(c.values())
    tied = [v for v,n in c.items() if n==top]
    return next(v for v in vals if v in tied), len(tied)>1   # tie: first in sample order

voting = {}
for pid in sorted({s["id"] for s in d["voting_samples"]}):
    ss = sorted([s for s in d["voting_samples"] if s["id"]==pid], key=lambda s:s["sample"])
    order = sorted(ss, key=lambda s:(-s["output_steps"], s["sample"]))
    top, bottom = order[:3], sorted(order[3:], key=lambda s:s["sample"])
    top = sorted(top, key=lambda s:s["sample"])
    entry = {"gold": ss[0]["gold"],
             "samples": [[s["sample"], s["output_steps"], s["final_value"]] for s in ss],
             "top_half_samples": [s["sample"] for s in top],
             "bottom_half_samples": [s["sample"] for s in bottom],
             "individual_correct": f"{sum(s['content_correct'] for s in ss)}/6"}
    for name, group in (("all",ss),("top_half",top),("bottom_half",bottom)):
        v, tie = vote(group)
        entry[name] = {"vote": v, "tie": tie, "correct": v == ss[0]["gold"]}
    voting[str(pid)] = entry
summary["voting"] = voting
summary["voting_totals"] = {k: f"{sum(v[k]['correct'] for v in voting.values())}/{len(voting)}"
                            for k in ("all","top_half","bottom_half")}
summary["voting_individual"] = f"{sum(s['content_correct'] for s in d['voting_samples'])}/{len(d['voting_samples'])}"
# do longer chains do better, sample by sample?
ss = d["voting_samples"]
summary["steps_vs_correct"] = {
  "avg_steps_correct": round(statistics.mean(s["output_steps"] for s in ss if s["content_correct"]),2),
  "avg_steps_wrong": round(statistics.mean(s["output_steps"] for s in ss if not s["content_correct"]),2),
  "no_final_value": [s["name"] for s in ss if s["final_value"] is None],
}
d["summary"] = summary
d["scoring_note"] = ("strict = pre-registered 'The answer is X' extraction; content = final stated "
                     "value read by eye. See analyze.py docstring for why both are reported.")
json.dump(d, open(os.path.join(OUT,"results.json"),"w"), ensure_ascii=False, indent=1)
print(json.dumps(summary, ensure_ascii=False, indent=1))
