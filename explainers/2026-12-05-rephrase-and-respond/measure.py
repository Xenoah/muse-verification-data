import subprocess, re, json, time, os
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

ITEMS=[
 ("L1","lastletter","Take the last letters of each word in \"Anna Smith\" and concatenate them in order.","at"),
 ("L2","lastletter","Take the last letters of each word in \"David Lee Park\" and concatenate them in order.","dek"),
 ("L3","lastletter","Take the last letters of each word in \"Maria Garcia\" and concatenate them in order.","aa"),
 ("L4","lastletter","Take the last letters of each word in \"John Brown Wilson\" and concatenate them in order.","nnn"),
 ("L5","lastletter","Take the last letters of each word in \"Emily Clark\" and concatenate them in order.","yk"),
 ("L6","lastletter","Take the last letters of each word in \"Robert Taylor Moore\" and concatenate them in order.","tre"),
 ("C1","coin","A coin is heads up. Ana flips the coin. Ben does not flip the coin. Flip means reverse. Is the coin still heads up? Answer yes or no.","no"),
 ("C2","coin","A coin is heads up. Ana does not flip the coin. Ben does not flip the coin. Flip means reverse. Is the coin still heads up? Answer yes or no.","yes"),
 ("C3","coin","A coin is tails up. Ana flips the coin. Ben flips the coin. Carla does not flip the coin. Flip means reverse. Is the coin still tails up? Answer yes or no.","yes"),
 ("E1","even","Ken was born on 14 March. Was Ken born on an even day? Here, 'even day' means the day of the month is an even number. Answer yes or no.","yes"),
 ("E2","even","Yuki was born on 7 November. Was Yuki born on an even month? Here, 'even month' means the month number is an even number. Answer yes or no.","no"),
 ("E3","even","Sara was born on 23 June. Was Sara born on an even month? Here, 'even month' means the month number is an even number. Answer yes or no.","yes"),
]
def build(cond, q):
    tail="Give the final answer in the form 'Final answer: <answer>'."
    if cond=="A":
        return f"{q}\n{tail}"
    return f"\"{q}\"\nRephrase and expand the question, and respond.\n{tail}"
def score(gen, gold):
    ms=list(re.finditer(r"Final answer:\s*([A-Za-z]+)", gen))
    fmt=len(ms)>0
    val=ms[-1].group(1).strip().lower() if fmt else None
    # loose: last yes/no or last standalone token pattern for letters: use final answer loose search
    return {"extracted":val,"format_ok":fmt,"correct":(val==gold)}
def attempt(cond, item, temp, seed, tag):
    pid,typ,q,gold=item
    gen,dt=run(build(cond,q), 300, temp=temp, seed=seed, tag=tag)
    s=score(gen,gold)
    return {"cond":cond,"id":pid,"type":typ,"gold":gold,"gen":gen,"time_s":dt,**s}
def main():
    results={"items":[(i[0],i[1],i[2],i[3]) for i in ITEMS],"main":[],"sensitivity":[]}
    for cond in ["A","B"]:
        for item in ITEMS:
            r=attempt(cond,item,0.0,42,f"main-{cond}-{item[0]}")
            results["main"].append(r)
            print("MAIN",cond,item[0],"OK" if r["correct"] else "WRONG","extr",r["extracted"],"fmt",r["format_ok"],flush=True)
            json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    sens=[i for i in ITEMS if i[0] in ("L2","C1","E2")]
    for cond in ["A","B"]:
        for seed in range(100,105):
            for item in sens:
                r=attempt(cond,item,0.7,seed,f"sens-{cond}-{seed}-{item[0]}")
                results["sensitivity"].append({"cond":cond,"seed":seed,"id":item[0],"correct":r["correct"],"extracted":r["extracted"],"format_ok":r["format_ok"],"gen":r["gen"]})
                print("SENS",cond,seed,item[0],"OK" if r["correct"] else "WRONG",flush=True)
                json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    json.dump(results,open(os.path.join(OUT,"results.json"),"w"),ensure_ascii=False,indent=1)
    print("DONE",flush=True)
if __name__=="__main__":
    main()
