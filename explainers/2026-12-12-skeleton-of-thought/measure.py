import subprocess, re, json, time, os, statistics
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
    r=subprocess.run([BIN,"-m",MODEL,"-p",full,"-n",str(n_tokens),"--temp",str(temp),"--seed",str(seed),"-t","4","--no-display-prompt"],capture_output=True,text=True,errors="replace",timeout=1200,stdin=subprocess.DEVNULL)
    gen=extract(r.stdout, full)
    dt=round(time.time()-t0,1)
    RAW.append({"tag":tag,"prompt":user_prompt,"temp":temp,"seed":seed,"gen":gen,"time_s":dt})
    json.dump(RAW,open(os.path.join(OUT,"raw_outputs.json"),"w"),ensure_ascii=False,indent=1)
    return gen, dt

QUESTIONS=[
 ("Q1","What are the main benefits and drawbacks of remote work for a small company? Answer in detail."),
 ("Q2","Explain the key factors to consider when choosing a laptop for programming."),
 ("Q3","Describe the main steps and precautions for starting vegetable gardening at home."),
 ("Q4","What are effective ways for an adult beginner to learn a foreign language?"),
 ("Q5","Explain the main causes of traffic congestion in large cities and possible countermeasures."),
 ("Q6","Describe the important points for planning a three-day trip to Kyoto."),
]
SKELETON_TMPL="""You are an AI assistant. Answer the question by first giving a skeleton of the answer, then expanding each point.

Question: {q}

Skeleton: Please give a skeleton of the answer as a list of very short points. Write only the numbered list of points, 3 to 6 points, each point in 3 to 7 words, and nothing else.

1."""
EXPAND_TMPL="""You are an AI assistant. Expand one point of an answer.

Question: {q}

Skeleton of the answer:
{skel}

Now expand point {idx}: "{point}". Write it very shortly in 1 to 2 sentences, and do not continue with other points. Start with "{idx}. {point}:"."""

def parse_points(gen):
    pts=[]
    for line in gen.split("\n"):
        m=re.match(r"\s*(\d+)[\.\)]\s*(.+)", line.strip())
        if m:
            pts.append(m.group(2).strip().strip("*").strip())
    return pts

def sot(q, tag):
    skel_gen, skel_t = run(SKELETON_TMPL.format(q=q), 90, 0.0, 42, tag=f"{tag}-skeleton")
    pts = parse_points("1. "+skel_gen if not skel_gen.lstrip().startswith("1") else skel_gen)
    if not pts:
        pts = parse_points(skel_gen)
    skel_text = "\n".join(f"{i+1}. {p}" for i,p in enumerate(pts))
    expands=[]
    for i,p in enumerate(pts):
        g,t = run(EXPAND_TMPL.format(q=q, skel=skel_text, idx=i+1, point=p), 90, 0.0, 42, tag=f"{tag}-expand{i+1}")
        expands.append({"point":p,"gen":g,"time_s":t})
    seq_total = round(skel_t + sum(e["time_s"] for e in expands),1)
    par_est = round(skel_t + (max(e["time_s"] for e in expands) if expands else 0),1)
    final = "\n".join(e["gen"] for e in expands)
    return {"skeleton_gen":skel_gen,"skeleton_time_s":skel_t,"points":pts,"n_points":len(pts),
            "expands":expands,"seq_total_s":seq_total,"parallel_est_s":par_est,
            "final_chars":len(final),"covered":len(expands)==len(pts) and len(pts)>0}

results={"questions":[]}
for qid,q in QUESTIONS:
    e={"id":qid,"question":q}
    g,t = run(q, 320, 0.0, 42, tag=f"{qid}-normal")
    e["normal"]={"gen":g,"time_s":t,"chars":len(g)}
    e["sot"]=sot(q, qid)
    e["speedup_est"]=round(t/e["sot"]["parallel_est_s"],2) if e["sot"]["parallel_est_s"] else None
    results["questions"].append(e)
    json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    print(qid,"normal",t,"s / SoT par-est",e["sot"]["parallel_est_s"],"s / speedup",e["speedup_est"],"/ points",e["sot"]["n_points"],flush=True)
# repeatability: Q1,Q2 temp 0.0 rerun
reps=[]
for qid,q in QUESTIONS[:2]:
    g,t = run(q, 320, 0.0, 42, tag=f"rep-{qid}-normal")
    s = sot(q, f"rep-{qid}")
    reps.append({"id":qid,"normal_time_s":t,"normal_chars":len(g),"sot_parallel_est_s":s["parallel_est_s"],"sot_seq_total_s":s["seq_total_s"],"n_points":s["n_points"],"speedup_est":round(t/s["parallel_est_s"],2) if s["parallel_est_s"] else None})
    print("rep",qid,"normal",t,"par-est",s["parallel_est_s"],flush=True)
results["repeatability"]=reps
json.dump(results,open(os.path.join(OUT,"results.json"),"w"),ensure_ascii=False,indent=1)
sp=[e["speedup_est"] for e in results["questions"] if e["speedup_est"]]
print("speedup median",statistics.median(sp),"mean",round(statistics.mean(sp),2),"min",min(sp),"max",max(sp))
print("points per Q",[e["sot"]["n_points"] for e in results["questions"]])
print("DONE")
