import re, json, collections, glob
res={}
for path in sorted(glob.glob('gen-*.txt')):
    txt=open(path).read()
    words=re.findall(r"[A-Za-z']+", txt)
    lw=[w.lower() for w in words]
    cnt=collections.Counter(lw)
    maxrun=1; run=1
    for a,b in zip(lw, lw[1:]):
        run = run+1 if a==b else 1
        maxrun=max(maxrun,run)
    res[path]={"chars":len(txt),"words":len(words),
      "distinct_ratio": round(len(cnt)/max(len(lw),1),3),
      "top_word": cnt.most_common(1)[0] if cnt else None,
      "top_share": round(cnt.most_common(1)[0][1]/max(len(lw),1),3) if cnt else 0,
      "max_same_word_run": maxrun,
      "text": txt}
    print(path, res[path]['words'], "distinct", res[path]['distinct_ratio'], "top", res[path]['top_word'], res[path]['top_share'], "maxrun", maxrun)
json.dump(res, open('gen-analysis.json','w'), indent=1, ensure_ascii=False)
