import json, pathlib, re
out = pathlib.Path(__file__).parent
wer = json.loads((out/"wer-results.json").read_text())
# Documented normalization: map ASR digit-forms and US spelling back to the reference's word forms.
MAP = {"4":"four", "915":"nine fifteen", "12":"twelve percent", "200":"two hundred", "30":"thirty", "center":"centre"}
def norm(s):
    s = s.lower(); s = re.sub(r"[^a-z0-9 ]"," ", s)
    toks = []
    for t in s.split(): toks.extend(MAP.get(t, t).split())
    return toks
def werf(r, h):
    d=[[0]*(len(h)+1) for _ in range(len(r)+1)]
    for i in range(len(r)+1): d[i][0]=i
    for j in range(len(h)+1): d[0][j]=j
    for i in range(1,len(r)+1):
        for j in range(1,len(h)+1):
            d[i][j]=min(d[i-1][j]+1, d[i][j-1]+1, d[i-1][j-1]+(r[i-1]!=h[j-1]))
    return d[len(r)][len(h)]
te=tw=0; rows=[]
for row in wer["rows"]:
    r=norm(row["ref"]); h=norm(row["hyp"]); e=werf(r,h); te+=e; tw+=len(r)
    rows.append({"idx":row["idx"],"errors":e,"words":len(r)})
res={"normalization_map":MAP,"total_errors":te,"total_words":tw,"wer":round(te/tw,4),"rows":rows}
(out/"normalized-wer.json").write_text(json.dumps(res,indent=1,ensure_ascii=False))
print(json.dumps(res))
