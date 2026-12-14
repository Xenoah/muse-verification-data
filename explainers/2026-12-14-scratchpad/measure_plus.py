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
    json.dump(RAW,open(os.path.join(OUT,"raw_outputs_plus.json"),"w"),ensure_ascii=False,indent=1)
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
PROBLEMS=[("P1",3,-2,5,4),("P2",-2,7,-3,3),("P3",5,4,-9,-2),("P4",1,-6,11,5),("P5",4,3,2,-3),("P6",-3,-5,8,2),("P7",2,-8,1,-4),("P8",6,1,-4,-1)]
FEWSHOT=[(2,3,1,2),(-1,5,-2,3),(3,-4,6,-1),(4,1,-5,1)]
def terms_of(a,b,c,x): return [a*x*x, b*x, c]
def answer_of(a,b,c,x): return a*x*x+b*x+c
def plus_prompt(a,b,c,x):
    lines=[]
    for (fa,fb,fc,fx) in FEWSHOT:
        t=terms_of(fa,fb,fc,fx); s1=t[0]+t[1]
        lines.append(f"Evaluate {fmt_poly(fa,fb,fc)} at x = {fx}\nScratch: {fa}*x**2: {t[0]}, {fb}*x: {t[1]}, {fc}: {t[2]}\nSum step 1: {t[0]} + {t[1]} = {s1}\nSum step 2: {s1} + {t[2]} = {answer_of(fa,fb,fc,fx)}\nAnswer: {answer_of(fa,fb,fc,fx)}")
    lines.append(f"Evaluate {fmt_poly(a,b,c)} at x = {x}\nScratch:")
    return "\n\n".join(lines)
def score(gen, ans, terms):
    m=list(re.finditer(r"Answer:\s*(-?\d+)", gen))
    extracted=int(m[-1].group(1)) if m else None
    line=gen.split("Answer:")[0]
    nums=re.findall(r":\s*(-?\d+)", line)
    terms_ok = ([int(v) for v in nums[-3:]]==terms) if len(nums)>=3 else False
    # sum steps: look for the two declared sum results
    sm=re.findall(r"Sum step 1:.*?=\s*(-?\d+)", gen)
    sm2=re.findall(r"Sum step 2:.*?=\s*(-?\d+)", gen)
    return {"extracted":extracted,"hit":extracted==ans,"has_marker":bool(m),"terms_ok":terms_ok,
            "sum1": int(sm[-1]) if sm else None, "sum2": int(sm2[-1]) if sm2 else None,
            "sum1_ok": (int(sm[-1])==terms[0]+terms[1]) if sm else None,
            "sum2_ok": (int(sm2[-1])==ans) if sm2 else None}
def main():
    results={"problems":[]}
    for pid,a,b,c,x in PROBLEMS:
        ans=answer_of(a,b,c,x); terms=terms_of(a,b,c,x)
        entry={"id":pid,"poly":fmt_poly(a,b,c),"x":x,"answer":ans,"terms":terms,"runs":[]}
        for s in range(5):
            gen,dt=run(plus_prompt(a,b,c,x),192,temp=0.7,seed=200+s,tag=f"{pid}-plus")
            entry["runs"].append({"gen":gen,"time_s":dt,**score(gen,ans,terms)})
        entry["correct"]=sum(r["hit"] for r in entry["runs"])
        results["problems"].append(entry)
        json.dump(results,open(os.path.join(OUT,"results_plus.json"),"w"),ensure_ascii=False,indent=1)
        print(pid, entry["correct"], flush=True)
    print("TOTAL", sum(e["correct"] for e in results["problems"]), "/40")
if __name__=="__main__":
    main()
