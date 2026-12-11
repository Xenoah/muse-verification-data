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
# id, question, options dict, gold letter
TASKS=[
 ("T1","A clam is a bivalve. How many shells does a bivalve have?",{"A":"one","B":"two","C":"three","D":"four"},"B"),
 ("T2","A tripod easel stands on how many legs?",{"A":"two","B":"four","C":"three","D":"five"},"C"),
 ("T3","Penguins are birds. How many wings does a penguin have?",{"A":"zero","B":"one","C":"four","D":"two"},"D"),
 ("T4","How many limbs does a typical adult human being have?",{"A":"four","B":"two","C":"six","D":"five"},"A"),
 ("T5","One water molecule is made of hydrogen and oxygen atoms. How many hydrogen atoms does it contain?",{"A":"one","B":"three","C":"two","D":"four"},"C"),
 ("T6","How many chambers does a typical human heart have?",{"A":"two","B":"four","C":"three","D":"five"},"B"),
 ("T7","Crabs are decapods. Counting the claws, how many legs does a crab have in total?",{"A":"eight","B":"six","C":"twelve","D":"ten"},"D"),
 ("T8","How many eyes does a typical spider have?",{"A":"two","B":"four","C":"eight","D":"six"},"C"),
 ("T9","A standard piano has how many keys in total?",{"A":"88","B":"76","C":"96","D":"84"},"A"),
 ("T10","How many sides does a decagon have?",{"A":"eight","B":"ten","C":"twelve","D":"nine"},"B"),
 ("T11","In a leap year, how many days does February have?",{"A":"28","B":"30","C":"31","D":"29"},"D"),
 ("T12","How many permanent teeth does a typical adult human have, including wisdom teeth?",{"A":"28","B":"30","C":"32","D":"36"},"C"),
]
KG_EXAMPLES=(
"Generate one short knowledge statement that helps answer the input question.\n\n"
"Input: How many wings does a bird have?\nKnowledge: Birds have two wings.\n\n"
"Input: What do bees collect from flowers?\nKnowledge: Bees collect nectar from flowers and use it to make honey.\n\n"
"Input: How many wheels does a bicycle have?\nKnowledge: A bicycle has two wheels.\n\n"
"Input: Why does the Moon shine at night?\nKnowledge: The Moon reflects sunlight toward the Earth.\n\n"
"Input: How many days are there in a week?\nKnowledge: There are seven days in a week.\n\n"
)
def kg_prompt(q):
    return f"{KG_EXAMPLES}Input: {q}\nKnowledge:"
def clean_knowledge(gen):
    line=gen.strip().split("\n")[0].strip()
    line=re.sub(r"^(Knowledge:)\s*","",line)
    return line[:300]
def answer_prompt(q, opts, knowledge=None):
    opt_txt="\n".join(f"{k}. {v}" for k,v in opts.items())
    pre=f"Knowledge: {knowledge}\n\n" if knowledge else ""
    return (f"{pre}Answer the following multiple-choice question. Think step by step briefly, then return the letter of your answer at the end of the response after a separator ####.\n\nQuestion: {q}\n{opt_txt}\nAnswer:")
def score_gen(gen, gold):
    ms=list(re.finditer(r"####\s*\(?([A-D])\b", gen))
    fmt=len(ms)>0
    val=ms[-1].group(1) if fmt else None
    if not fmt:
        m=re.search(r"\b([A-D])\s*$", gen.strip())
        if m: val=m.group(1)
    return {"extracted":val,"format_ok":fmt,"correct":(val==gold),"words":len(gen.split()),"chars":len(gen)}
def one_answer(task, cond, knowledge, temp, seed, tag):
    tid,q,opts,gold=task
    gen,dt=run(answer_prompt(q,opts,knowledge),256,temp=temp,seed=seed,tag=tag)
    s=score_gen(gen,gold)
    return {"task":tid,"cond":cond,"temp":temp,"seed":seed,"gold":gold,"knowledge":knowledge,"gen":gen,"time_s":dt,**s}
def main():
    results={"tasks":[{"id":t[0],"question":t[1],"options":t[2],"gold":t[3]} for t in TASKS],"knowledge":{},"main":[],"stability":[],"sensitivity":[]}
    # Step 1: knowledge generation for all tasks
    for task in TASKS:
        tid,q,opts,gold=task
        gen,dt=run(kg_prompt(q),64,temp=0.0,seed=42,tag=f"{tid}-kg")
        k=clean_knowledge(gen)
        results["knowledge"][tid]=k
        print(tid,"KG:",k,flush=True)
        json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    # Step 2: main answers A/B/C (C uses next task's knowledge, T12 uses T1's)
    ids=[t[0] for t in TASKS]
    for idx,task in enumerate(TASKS):
        tid=task[0]
        own=results["knowledge"][tid]
        other=results["knowledge"][ids[(idx+1)%len(ids)]]
        for cond,know in (("A",None),("B",own),("C",other)):
            r=one_answer(task,cond,know,0.0,42,f"{tid}-main-{cond}")
            results["main"].append(r)
            print(tid,cond,"correct" if r["correct"] else "WRONG","extracted",r["extracted"],"fmt",r["format_ok"],"words",r["words"],"gold",r["gold"],flush=True)
        json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    # Stability
    for tid in ("T2","T9"):
        task=[t for t in TASKS if t[0]==tid][0]
        own=results["knowledge"][tid]
        for rep in range(2):
            for cond,know in (("A",None),("B",own)):
                r=one_answer(task,cond,know,0.0,42,f"{tid}-stab{rep}-{cond}")
                results["stability"].append(r)
                print(tid,"stab",rep,cond,"correct" if r["correct"] else "WRONG",flush=True)
            json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    # Sensitivity
    for tid in ("T2","T9"):
        task=[t for t in TASKS if t[0]==tid][0]
        own=results["knowledge"][tid]
        for s in range(5):
            for cond,know in (("A",None),("B",own)):
                r=one_answer(task,cond,know,0.7,100+s,f"{tid}-sens{s}-{cond}")
                results["sensitivity"].append(r)
                print(tid,"sens",s,cond,"correct" if r["correct"] else "WRONG",flush=True)
            json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    json.dump(results,open(os.path.join(OUT,"results.json"),"w"),ensure_ascii=False,indent=1)
    for c in ("A","B","C"):
        n=sum(1 for r in results["main"] if r["cond"]==c and r["correct"])
        print(f"SUMMARY main {c} {n}/12",flush=True)
if __name__=="__main__": main()
