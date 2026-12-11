import json, re, os
OUT=os.path.dirname(os.path.abspath(__file__))
res=json.load(open(os.path.join(OUT,"results_incremental.json")))
def declared(gen, gold):
    # candidates: #### number, "answer is X", "total ... is X", last standalone number at end
    cands=[]
    for m in re.finditer(r"####\s*\$?([\-0-9][0-9,]*(?:\.[0-9]+)?)", gen): cands.append(("hash",m.group(1)))
    for m in re.finditer(r"(?:answer is|Answer:|equals|is therefore|total(?: cost)? is|has now|are left|remain|will take|needs|gets|have)\s*[:\-]?\s*\$?([\-0-9][0-9,]*(?:\.[0-9]+)?)", gen, re.I): cands.append(("phrase",m.group(1)))
    # final number in last 200 chars
    tail=gen[-260:]
    nums=re.findall(r"([\-0-9][0-9,]*(?:\.[0-9]+)?)\s*(?:yen|km/h|km per hour|cm|cups|days|weeks|pieces|students|pens|muffins|candies)?\.?\s*$", tail.strip())
    return cands, nums
out=[]
for r in res["main"]:
    gen=r["gen"]; gold=r["gold"]
    cands, tailnums = declared(gen, gold)
    # heuristic declared: prefer ####, else last phrase candidate, else tail number
    val=None; how=None
    if cands and cands[0][0]=="hash": val=cands[0][1]; how="hash"
    elif cands: val=cands[-1][1]; how="phrase:"+cands[-1][0]
    elif tailnums: val=tailnums[-1]; how="tail"
    if val: val=val.replace(",",""); val=val[:-2] if val.endswith(".0") else val
    out.append({"task":r["task"],"cond":r["cond"],"gold":gold,"strict_extracted":r["extracted"],"strict_correct":r["correct"],"declared":val,"how":how,"declared_correct":(val==gold),"gen_tail":gen[-200:].replace("\n"," ")})
    print(r["task"],r["cond"],"gold",gold,"strict",r["extracted"],r["correct"],"| declared",val,val==gold,how)
json.dump(out,open(os.path.join(OUT,"rescoring.json"),"w"),ensure_ascii=False,indent=1)
for cond in ("A","B","C"):
    sub=[o for o in out if o["cond"]==cond]
    print(cond,"strict",sum(o["strict_correct"] for o in sub),"/",len(sub),"declared",sum(o["declared_correct"] for o in sub),"/",len(sub))
