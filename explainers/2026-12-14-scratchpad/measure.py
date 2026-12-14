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
def run(user_prompt, n_tokens, temp=0.7, seed=42, tag=""):
    full=f"<|im_start|>system\nYou are a helpful assistant.<|im_end|>\n<|im_start|>user\n{user_prompt}<|im_end|>\n<|im_start|>assistant\n"
    t0=time.time()
    r=subprocess.run([BIN,"-m",MODEL,"-p",full,"-n",str(n_tokens),"--temp",str(temp),"--seed",str(seed),"-t","4","--no-display-prompt"],capture_output=True,text=True,errors="replace",timeout=1200,stdin=subprocess.DEVNULL)
    gen=extract(r.stdout, full)
    dt=round(time.time()-t0,1)
    RAW.append({"tag":tag,"prompt":user_prompt,"temp":temp,"seed":seed,"gen":gen,"time_s":dt})
    json.dump(RAW,open(os.path.join(OUT,"raw_outputs.json"),"w"),ensure_ascii=False,indent=1)
    return gen, dt

def fmt_poly(a,b,c):
    def term(coef, var, first=False):
        if coef==0: return ""
        sign = "-" if coef<0 else ("+" if not first else "")
        mag = abs(coef)
        coef_s = "" if (mag==1 and var) else str(mag)
        return f"{sign}{coef_s}{var}"
    s = term(a,"x**2",True) + term(b,"x") + (("+" if c>0 else "-")+str(abs(c)) if c!=0 else "")
    return s

# (id, a, b, c, x)  answer = a*x^2 + b*x + c ; terms = [a*x^2, b*x, c]
PROBLEMS=[
 ("P1",3,-2,5,4),
 ("P2",-2,7,-3,3),
 ("P3",5,4,-9,-2),
 ("P4",1,-6,11,5),
 ("P5",4,3,2,-3),
 ("P6",-3,-5,8,2),
 ("P7",2,-8,1,-4),
 ("P8",6,1,-4,-1),
]
FEWSHOT=[
 (2,3,1,2),
 (-1,5,-2,3),
 (3,-4,6,-1),
 (4,1,-5,1),
]
def terms_of(a,b,c,x): return [a*x*x, b*x, c]
def answer_of(a,b,c,x): return a*x*x+b*x+c

def direct_prompt(a,b,c,x):
    lines=[]
    for (fa,fb,fc,fx) in FEWSHOT:
        lines.append(f"Evaluate {fmt_poly(fa,fb,fc)} at x = {fx}\nAnswer: {answer_of(fa,fb,fc,fx)}")
    lines.append(f"Evaluate {fmt_poly(a,b,c)} at x = {x}\nAnswer:")
    return "\n\n".join(lines)

def scratch_prompt(a,b,c,x):
    lines=[]
    for (fa,fb,fc,fx) in FEWSHOT:
        t=terms_of(fa,fb,fc,fx)
        lines.append(f"Evaluate {fmt_poly(fa,fb,fc)} at x = {fx}\nScratch: {fa}*x**2: {t[0]}, {fb}*x: {t[1]}, {fc}: {t[2]}\nAnswer: {answer_of(fa,fb,fc,fx)}")
    t=terms_of(a,b,c,x)
    lines.append(f"Evaluate {fmt_poly(a,b,c)} at x = {x}\nScratch:")
    return "\n\n".join(lines)

def score(gen, ans, terms=None):
    m=list(re.finditer(r"Answer:\s*(-?\d+)", gen))
    extracted=int(m[-1].group(1)) if m else None
    hit = (extracted==ans)
    terms_ok=None
    if terms is not None:
        tm=re.search(r"Scratch:\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)", gen.replace("*x**2:",":").replace("*x:",":"))
        # simpler: pull the three integers right after the three colons in the Scratch line
        line=gen.split("Answer:")[0]
        nums=re.findall(r":\s*(-?\d+)", line)
        if len(nums)>=3:
            got=[int(v) for v in nums[-3:]]
            terms_ok = (got==terms)
        else:
            terms_ok=False
    return {"extracted":extracted,"hit":hit,"has_marker":bool(m),"terms_ok":terms_ok}

def main():
    results={"problems":[]}
    for pid,a,b,c,x in PROBLEMS:
        ans=answer_of(a,b,c,x); terms=terms_of(a,b,c,x)
        entry={"id":pid,"poly":fmt_poly(a,b,c),"x":x,"answer":ans,"terms":terms,"conds":{}}
        for cond,prompt,ntok in [("direct",direct_prompt(a,b,c,x),32),("scratchpad",scratch_prompt(a,b,c,x),160)]:
            runs=[]
            for s in range(5):
                gen,dt=run(prompt,ntok,temp=0.7,seed=200+s,tag=f"{pid}-{cond}")
                sc=score(gen,ans,terms if cond=="scratchpad" else None)
                runs.append({"gen":gen,"time_s":dt,**sc})
            entry["conds"][cond]={"runs":runs,"correct":sum(r["hit"] for r in runs)}
        results["problems"].append(entry)
        json.dump(results,open(os.path.join(OUT,"results.json"),"w"),ensure_ascii=False,indent=1)
        print(pid, {k:v["correct"] for k,v in entry["conds"].items()}, flush=True)
    tot={c:sum(e["conds"][c]["correct"] for e in results["problems"]) for c in ["direct","scratchpad"]}
    print("TOTAL", tot, "/40 each")
if __name__=="__main__":
    main()
