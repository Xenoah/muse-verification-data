import os, json, re, collections, datetime
root="~/workspace"
start=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
per={}; ext=collections.Counter(); ext_bytes=collections.Counter()
total_files=0; total_bytes=0; total_dirs=0; symlinks=0; errors=[]
largest=[]
mtime1980=0
email_pat=re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
email_paths=0
for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
    total_dirs+=1
    rel_top = os.path.relpath(dirpath, root).split(os.sep)[0] if os.path.relpath(dirpath, root)!="." else "(root)"
    for fn in filenames:
        fp=os.path.join(dirpath, fn)
        try:
            st=os.lstat(fp)
        except Exception as e:
            errors.append(str(e)); continue
        if os.path.islink(fp): symlinks+=1
        sz=st.st_size
        total_files+=1; total_bytes+=sz
        e=per.setdefault(rel_top, {"files":0,"bytes":0,"dirs":0}); e["files"]+=1; e["bytes"]+=sz
        extn=os.path.splitext(fn)[1].lower() or "(none)"; ext[extn]+=1; ext_bytes[extn]+=sz
        if st.st_mtime < 315532800: mtime1980+=1
        if email_pat.search(os.path.relpath(fp, root)): email_paths+=1
        largest.append((sz, os.path.relpath(fp, root)))
    # dirs per top approx counted separately below
# dirs per top
for name in per:
    pass
finish=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
largest.sort(reverse=True)
out={"root":root,"measured_at_start":start.isoformat(),"measured_at_finish":finish.isoformat(),
"total_files":total_files,"total_bytes":total_bytes,"total_dirs_including_root":total_dirs,"symlinks":symlinks,
"walk_errors":len(errors),"distinct_extensions":len(ext),"top_level_count":len(per),
"per_top_level":sorted([{"name":k,**v} for k,v in per.items()], key=lambda x:-x["bytes"]),
"top_extensions_by_count":ext.most_common(20),"top_extensions_by_bytes":sorted(ext_bytes.items(), key=lambda x:-x[1])[:20],
"largest_files":[{"bytes":s,"path":p} for s,p in largest[:20]],"mtime_before_1980_approx":mtime1980,"email_pattern_in_relative_paths":email_paths}
with open(os.path.expanduser("~/workspace/goals/goal/hidden_files/audit-028/audit-028-results.json"),"w") as f: json.dump(out,f,ensure_ascii=False,indent=1)
print(json.dumps({k:out[k] for k in ["total_files","total_bytes","total_dirs_including_root","symlinks","walk_errors","distinct_extensions","top_level_count","email_pattern_in_relative_paths"]},indent=1))
print("top5", out["per_top_level"][:5])
