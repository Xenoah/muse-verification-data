#!/usr/bin/env python3
import json, os, random, re, sys, time
OUT=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(OUT,"measure.py")).read().split("rng =")[0].split("import json")[1].replace(", os, random, re, sys, time","")) if False else None
import importlib.util
# reuse name pools from measure.py by parsing
src=open(os.path.join(OUT,"measure.py")).read()
FIRST=eval(src.split("FIRST = ")[1].split("\n")[0]); LAST=eval(src.split("LAST = ")[1].split("\n")[0])
rng=random.Random(20261225)
POOL=[f"{a} {b}" for a in FIRST for b in LAST]
LISTS=[rng.sample(POOL,20) for _ in range(20)]
GOLD=[l[9] for l in LISTS]
def query(lst):
    return ("Here's a list of names:\n\n"+", ".join(lst)+"\n\nWhat's the 10th name? Reply with the name only, in the format: The answer is <NAME>.")
def wrap(p): return f"<|im_start|>user\n{p}<|im_end|>\n<|im_start|>assistant\n"
if sys.argv[1]=="prepare":
    P=os.path.join(OUT,"prompts_supp"); O=os.path.join(OUT,"outputs_supp")
    os.makedirs(P,exist_ok=True); os.makedirs(O,exist_ok=True)
    jobs=[]
    for i,lst in enumerate(LISTS):
        q=query(lst)
        conds={"base":q,"rep2":q+"\n\n"+q,"rep3":q+"\n\nLet me repeat that:\n\n"+q+"\n\nLet me repeat that one more time:\n\n"+q,"pad":q+"\n\nIgnore these periods (they are irrelevant) and answer the above question: "+"."*len(q)}
        for c,p in conds.items():
            jobs.append(dict(name=f"s{i:02d}-{c}",qid=i,cond=c))
            pf=os.path.join(P,f"s{i:02d}-{c}.txt"); open(pf,"w").write(wrap(p))
            with open(os.path.join(OUT,"manifest_supp.tsv"),"a") as f:
                f.write("\t".join([f"s{i:02d}-{c}","0.0","42","32",pf,os.path.join(O,f"s{i:02d}-{c}.txt")])+"\n")
    json.dump(dict(lists=LISTS,gold=GOLD),open(os.path.join(OUT,"jobs_supp.json"),"w"),indent=1)
    print(len(jobs),"supp jobs; gold:",GOLD)
elif sys.argv[1]=="collect":
    O=os.path.join(OUT,"outputs_supp"); data=json.load(open(os.path.join(OUT,"jobs_supp.json")))
    lists,gold=data["lists"],data["gold"]
    def load(n):
        p=os.path.join(O,n+".txt"); return open(p).read().strip() if os.path.exists(p) else ""
    def extract(t,lst):
        m=re.findall(r"The answer is\s+([A-Z][a-z]+ [A-Z][a-z]+)",t)
        if m: return m[-1],"answer_form"
        hits=[n for n in lst if n in t]
        return (hits[-1],"name_in_text_fallback") if hits else (None,"no_name")
    records=[]
    for i in range(20):
        rec=dict(qid=i,gold=gold[i],answers={},how={},texts={})
        for c in ["base","rep2","rep3","pad"]:
            t=load(f"s{i:02d}-{c}"); a,h=extract(t,lists[i])
            rec["answers"][c]=a; rec["how"][c]=h; rec["texts"][c]=t; rec[c+"_correct"]=(a==gold[i])
            rec[c+"_pos"]=(lists[i].index(a)+1) if a in lists[i] else None
        records.append(rec)
    agg={c:dict(correct=sum(1 for r in records if r[c+"_correct"]),total=20) for c in ["base","rep2","rep3","pad"]}
    for c in agg: agg[c]["accuracy"]=agg[c]["correct"]/20
    import statistics
    mae={c:round(statistics.mean(abs(r[c+"_pos"]-10) for r in records if r[c+"_pos"]),2) for c in ["base","rep2","rep3","pad"]}
    json.dump(dict(aggregate=agg,mae_from_10th=mae,records=records),open(os.path.join(OUT,"results_supp.json"),"w"),indent=1,ensure_ascii=False)
    print(json.dumps(agg,indent=1)); print("MAE:",mae)
    for r in records: print(r["qid"],"gold",r["gold"],r["answers"],{c:r[c+"_correct"] for c in ["base","rep2","rep3","pad"]},"pos",{c:r[c+"_pos"] for c in ["base","rep2","rep3","pad"]})
