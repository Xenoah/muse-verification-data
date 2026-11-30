import json, importlib.util
spec=importlib.util.spec_from_file_location("m","measure.py")
m=importlib.util.module_from_spec(spec)
import sys; sys.modules["m"]=m
# prevent main() from running: measure.py guards with __main__, module name is "m" so safe
spec.loader.exec_module(m)
d=json.load(open("results_incremental.json"))
raw=json.load(open("raw_outputs.json"))
# reconstruct T9 sens4 A (seed 104) from raw
task=[t for t in m.TASKS if t[0]=="T9"][0]
a=[r for r in raw if r["tag"]=="T9-sens4-A"][0]
s=m.score_gen(a["gen"], task[2])
recA={"task":"T9","cond":"A","temp":0.7,"seed":104,"gold":task[2],"gen":a["gen"],"time_s":a["time_s"],**s}
d["sensitivity"].append(recA)
print("reconstructed A:", recA["correct"], recA["extracted"], recA["words"])
# run missing T9 sens4 B (seed 104, temp 0.7) - import RAW state so raw_outputs stays complete
m.RAW.extend(raw)
r=m.one(task,"B",0.7,104,"T9-sens4-B")
d["sensitivity"].append(r)
print("ran B:", r["correct"], r["extracted"], r["words"])
json.dump(d,open("results.json","w"),ensure_ascii=False,indent=1)
for c in ("A","B","C"):
    n=sum(1 for x in d["main"] if x["cond"]==c and x["correct"])
    print("SUMMARY main",c,f"{n}/12")
print("sens total", len(d["sensitivity"]))
