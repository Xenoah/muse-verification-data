import subprocess, re, json, time, os, random, statistics
BIN="~/workspace/research-002/llama.cpp/build/bin/llama-cli"
MODEL="~/workspace/research-002/models/qwen2.5-1.5b-instruct-q4_k_m.gguf"
OUT=os.path.dirname(os.path.abspath(__file__))
RAW=[]
def extract(raw, full):
    cut=raw.find("\n[ Prompt:")
    if cut<0: cut=raw.find("[ Prompt:")
    body=raw[:cut] if cut>=0 else raw
    starts=[0]
    i=body.rfind(full)
    if i>=0: starts.append(i+len(full))
    j=body.rfind("... (truncated)")
    if j>=0: starts.append(j+len("... (truncated)"))
    k=body.rfind("<|im_start|>assistant\n")
    if k>=0: starts.append(k+len("<|im_start|>assistant\n"))
    return body[max(starts):].strip()
def run(user_prompt, n_tokens, temp=0.0, seed=42, tag=""):
    full=f"<|im_start|>system\nYou are a helpful assistant.<|im_end|>\n<|im_start|>user\n{user_prompt}<|im_end|>\n<|im_start|>assistant\n"
    t0=time.time()
    r=subprocess.run([BIN,"-m",MODEL,"-p",full,"-n",str(n_tokens),"--temp",str(temp),"--seed",str(seed),"-t","4","--no-display-prompt"],capture_output=True,text=True,errors="replace",timeout=900,stdin=subprocess.DEVNULL)
    gen=extract(r.stdout, full)
    dt=round(time.time()-t0,1)
    RAW.append({"tag":tag,"prompt":user_prompt,"temp":temp,"seed":seed,"gen":gen,"time_s":dt})
    json.dump(RAW,open(os.path.join(OUT,"raw_outputs.json"),"w"),ensure_ascii=False,indent=1)
    return gen, dt
def fmt(lst): return ", ".join(str(x) for x in lst)
def parse_numbers(gen):
    # take the last line/block that contains numbers; use all numbers in the generation's final answer segment
    # Strategy: find all sequences of digits; if model echoes input, the sorted output should be the last long sequence.
    # We take numbers from the last non-empty line that has >=2 numbers, else all numbers.
    lines=[l for l in gen.split("\n") if re.search(r"\d", l)]
    for l in reversed(lines):
        nums=[int(x) for x in re.findall(r"\d+", l)]
        if len(nums)>=2:
            return nums
    return [int(x) for x in re.findall(r"\d+", gen)]
def error_scope(inp, out):
    if not out: return None
    X=sum(1 for i in range(len(out)-1) if out[i]>out[i+1])
    from collections import Counter
    ci, co = Counter(inp), Counter(out)
    Y=sum(abs(co.get(d,0)-ci.get(d,0)) for d in range(10))
    return X+Y, X, Y
def sort_prompt(lst):
    return f"Sort the following list of numbers in ascending order. Reply with only the sorted numbers, separated by commas, and nothing else.\n\nList: {fmt(lst)}"
def merge_prompt(a,b):
    return f"Merge the following two sorted lists into one sorted list in ascending order. Reply with only the merged numbers, separated by commas, and nothing else.\n\nList 1: {fmt(a)}\nList 2: {fmt(b)}"

rng=random.Random(20261211)
LISTS=[[rng.randint(0,9) for _ in range(32)] for _ in range(8)]
results={"lists":[]}
for idx,inp in enumerate(LISTS):
    lid=f"L{idx+1}"
    entry={"id":lid,"input":inp,"gold":sorted(inp)}
    g,dt=run(sort_prompt(inp),160,0.0,42,tag=f"io-{lid}")
    out=parse_numbers(g)
    es=error_scope(inp,out)
    entry["io"]={"gen":g,"parsed":out,"error_scope":es[0] if es else None,"X":es[1] if es else None,"Y":es[2] if es else None,"exact":out==sorted(inp),"time_s":dt}
    # GoT-lite
    chunks=[inp[i*8:(i+1)*8] for i in range(4)]
    sorted_chunks=[]; chunk_details=[]
    total_t=0.0
    for ci,ch in enumerate(chunks):
        g,dt=run(sort_prompt(ch),160,0.0,42,tag=f"got-{lid}-chunk{ci+1}")
        total_t+=dt
        o=parse_numbers(g)
        sorted_chunks.append(o)
        chunk_details.append({"input":ch,"gen":g,"parsed":o,"time_s":dt})
    m1g,m1t=run(merge_prompt(sorted_chunks[0],sorted_chunks[1]),160,0.0,42,tag=f"got-{lid}-merge1"); total_t+=m1t
    m1=parse_numbers(m1g)
    m2g,m2t=run(merge_prompt(sorted_chunks[2],sorted_chunks[3]),160,0.0,42,tag=f"got-{lid}-merge2"); total_t+=m2t
    m2=parse_numbers(m2g)
    fg,ft=run(merge_prompt(m1,m2),160,0.0,42,tag=f"got-{lid}-mergefinal"); total_t+=ft
    fout=parse_numbers(fg)
    es=error_scope(inp,fout)
    entry["got"]={"chunks":chunk_details,"merge1":{"gen":m1g,"parsed":m1,"time_s":m1t},"merge2":{"gen":m2g,"parsed":m2,"time_s":m2t},"final":{"gen":fg,"parsed":fout,"time_s":ft},"error_scope":es[0] if es else None,"X":es[1] if es else None,"Y":es[2] if es else None,"exact":fout==sorted(inp),"total_time_s":round(total_t,1)}
    results["lists"].append(entry)
    json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    print(lid,"IO es",entry["io"]["error_scope"],"GoT es",entry["got"]["error_scope"],flush=True)
# repeatability: L1,L2 with temp 0.7 seeds 7,8 for both conditions
reps=[]
for entry in results["lists"][:2]:
    inp=entry["input"]; lid=entry["id"]
    for seed in [7,8]:
        g,dt=run(sort_prompt(inp),160,0.7,seed,tag=f"rep-io-{lid}-s{seed}")
        out=parse_numbers(g); es=error_scope(inp,out)
        reps.append({"id":lid,"cond":"io","seed":seed,"parsed":out,"error_scope":es[0] if es else None,"time_s":dt})
        chunks=[inp[i*8:(i+1)*8] for i in range(4)]
        sc=[]
        for ci,ch in enumerate(chunks):
            g,_=run(sort_prompt(ch),160,0.7,seed,tag=f"rep-got-{lid}-s{seed}-chunk{ci+1}")
            sc.append(parse_numbers(g))
        m1=parse_numbers(run(merge_prompt(sc[0],sc[1]),160,0.7,seed,tag=f"rep-got-{lid}-s{seed}-merge1")[0])
        m2=parse_numbers(run(merge_prompt(sc[2],sc[3]),160,0.7,seed,tag=f"rep-got-{lid}-s{seed}-merge2")[0])
        fout=parse_numbers(run(merge_prompt(m1,m2),160,0.7,seed,tag=f"rep-got-{lid}-s{seed}-mergefinal")[0])
        es=error_scope(inp,fout)
        reps.append({"id":lid,"cond":"got","seed":seed,"parsed":fout,"error_scope":es[0] if es else None})
        print("rep",lid,seed,"done",flush=True)
results["repeatability"]=reps
json.dump(results,open(os.path.join(OUT,"results.json"),"w"),ensure_ascii=False,indent=1)
io_es=[e["io"]["error_scope"] for e in results["lists"]]
got_es=[e["got"]["error_scope"] for e in results["lists"]]
print("IO median",statistics.median(io_es),"mean",round(statistics.mean(io_es),2),"exact",sum(e["io"]["exact"] for e in results["lists"]))
print("GoT median",statistics.median(got_es),"mean",round(statistics.mean(got_es),2),"exact",sum(e["got"]["exact"] for e in results["lists"]))
print("DONE")
