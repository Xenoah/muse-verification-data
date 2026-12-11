import json, os
from collections import defaultdict
OUT=os.path.dirname(os.path.abspath(__file__))
d=json.load(open(os.path.join(OUT,"results.json")))
def agg(rows):
    a=defaultdict(lambda:{"n":0,"strict":0,"loose":0,"fmt":0})
    for r in rows:
        x=a[r["candidate"]]; x["n"]+=1; x["strict"]+=r["correct"]; x["loose"]+=r["correct_loose"]; x["fmt"]+=r["format_ok"]
    return dict(a)
out={"validation":agg(d["validation"]),"test":agg(d["test"]),"sensitivity":agg(d["sensitivity"]),
     "val_scores":d["val_scores"],"local_selected":d["local_selected"],
     "total_trials":len(d["validation"])+len(d["test"])+len(d["sensitivity"])}
json.dump(out,open(os.path.join(OUT,"rescoring.json"),"w"),ensure_ascii=False,indent=1)
print(json.dumps(out,ensure_ascii=False,indent=1))
# failure excerpts
for sec in ("validation","test"):
    for r in d[sec]:
        if not r["correct"]:
            print("----",sec,r["candidate"],r["id"],"gold",r["gold"],"loose",r["correct_loose"],"fmt",r["format_ok"])
            print(r["gen"][:400].replace("\n"," / "))
