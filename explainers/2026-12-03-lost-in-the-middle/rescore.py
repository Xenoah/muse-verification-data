import json, os, collections
OUT=os.path.dirname(os.path.abspath(__file__))
d=json.load(open(os.path.join(OUT,"results.json")))
# Content correctness = loose extraction (model answered with a bare 4-digit code in almost all runs;
# the #### prefix was specified but rarely produced -> format violation, recorded separately per series rules)
def agg(rows, key):
    c=collections.Counter(); f=collections.Counter()
    for r in rows:
        c[key(r)]+= (1 if r["correct_loose"] else 0)
        f[key(r)]+= (1 if r["format_ok"] else 0)
    n=collections.Counter()
    for r in rows: n[key(r)]+=1
    return {k:{"correct":c[k],"n":n[k],"acc":round(c[k]/n[k],3),"format_ok":f[k]} for k in sorted(n, key=str)}
out={
 "main_by_pos": agg(d["main"], lambda r: r["pos"]),
 "sens_by_pos": agg(d["sensitivity"], lambda r: r["pos"]),
 "sens_by_set_pos": agg(d["sensitivity"], lambda r: r["set"]+"-pos"+str(r["pos"])),
 "main_rows":[{"set":r["set"],"pos":r["pos"],"gold":r["gold"],"extracted_loose":r["extracted_loose"],"correct_loose":r["correct_loose"],"format_ok":r["format_ok"],"gen":r["gen"]} for r in d["main"]],
}
json.dump(out, open(os.path.join(OUT,"rescoring.json"),"w"), ensure_ascii=False, indent=1)
print(json.dumps({k:out[k] for k in ("main_by_pos","sens_by_pos")}, indent=1))
for r in out["main_rows"]: print(r["set"], r["pos"], r["gold"], r["extracted_loose"], r["correct_loose"])
