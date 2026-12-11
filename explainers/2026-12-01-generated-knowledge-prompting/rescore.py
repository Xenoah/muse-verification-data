import json, re, os
OUT=os.path.dirname(os.path.abspath(__file__))
res=json.load(open(os.path.join(OUT,"results.json")))
def declared(gen):
    m=re.search(r"####\s*\(?([A-D])\b", gen)
    if m: return m.group(1)
    m=re.search(r"(?:^|\n)\s*\(?([A-D])[\.\)]\s", gen)
    if m: return m.group(1)
    m=re.search(r"\banswer is\s*\(?([A-D])\b", gen, re.I)
    if m: return m.group(1)
    return None
out={}
for sec in ("main","stability","sensitivity"):
    rows=[]
    for r in res[sec]:
        d=declared(r["gen"])
        rows.append({"task":r["task"],"cond":r["cond"],"temp":r["temp"],"seed":r["seed"],"gold":r["gold"],"strict_extracted":r["extracted"],"strict_correct":r["correct"],"format_ok":r["format_ok"],"declared":d,"declared_correct":(d==r["gold"])})
    out[sec]=rows
    if sec=="main":
        for c in ("A","B","C"):
            s=sum(1 for x in rows if x["cond"]==c and x["strict_correct"]); d=sum(1 for x in rows if x["cond"]==c and x["declared_correct"]); f=sum(1 for x in rows if x["cond"]==c and x["format_ok"])
            print(f"main {c}: strict {s}/12 declared {d}/12 format_ok {f}/12")
    else:
        for c in ("A","B"):
            tot=[x for x in rows if x["cond"]==c]; d=sum(1 for x in tot if x["declared_correct"])
            print(f"{sec} {c}: declared {d}/{len(tot)}")
json.dump(out,open(os.path.join(OUT,"rescoring.json"),"w"),ensure_ascii=False,indent=1)
print("wrote rescoring.json")
