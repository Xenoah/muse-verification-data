import subprocess, time, os, json, hashlib, resource
BIN="~/sdtest-work/sd-bin24/sd-cli"
MODEL="~/sdtest-work/model-q8_0.gguf"
OUT="~/workspace/goals/goal/hidden_files/audit-042"
os.environ["LD_LIBRARY_PATH"]="~/sdtest-work/sd-bin24"
jobs=[
 ("A1", "a woman wearing glasses in a professional office, photograph", "", 42),
 ("A2", "a woman wearing glasses in a professional office, photograph", "glasses", 42),
 ("B1", "a rusty old coin on a wooden table, photograph", "", 42),
 ("B2", "a rusty old coin on a wooden table, photograph", "rusty", 42),
 ("C1", "a professional office desk with a laptop, photograph", "", 42),
 ("C2", "a professional office desk with a laptop, photograph", "glasses", 42),
 ("A1s", "a woman wearing glasses in a professional office, photograph", "", 123),
 ("A2s", "a woman wearing glasses in a professional office, photograph", "glasses", 123),
]
results=[]
for jid,pos,neg,seed in jobs:
    out=f"{OUT}/{jid}.png"
    if os.path.exists(out):
        print("skip",jid,flush=True); continue
    cmd=[BIN,"-m",MODEL,"-p",pos,"-n",neg,"-W","256","-H","256","--steps","20","--cfg-scale","7.0","-t","4","-s",str(seed),"-o",out]
    t0=time.time()
    r=subprocess.run(cmd,capture_output=True,text=True)
    wall=time.time()-t0
    rss=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss/1024.0
    sha=hashlib.sha256(open(out,'rb').read()).hexdigest() if os.path.exists(out) else None
    size=os.path.getsize(out) if os.path.exists(out) else 0
    rec={"id":jid,"prompt":pos,"negative_prompt":neg,"seed":seed,"width":256,"height":256,"steps":20,"cfg":7.0,"threads":4,"wall_seconds":round(wall,2),"peak_rss_mb_cumulative":round(rss,1),"sha256":sha,"size_bytes":size,"returncode":r.returncode}
    results.append(rec)
    print(jid,rec,flush=True)
    with open(f"{OUT}/results-partial.json","w") as f: json.dump(results,f,indent=2,ensure_ascii=False)
print("DONE")
