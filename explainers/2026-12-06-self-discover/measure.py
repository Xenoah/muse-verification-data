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
 ("W1","Mina buys 3 packs of pens. Each pack contains 8 pens. She gives 5 pens to her brother and then buys 2 more packs of 8 pens. How many pens does she have now?",35),
 ("W2","A train travels at 60 kilometers per hour for 2 hours, and then at 40 kilometers per hour for 3 hours. How many kilometers does it travel in total?",240),
 ("W3","Tom has 5 boxes with 12 marbles in each box. He loses 4 marbles. He then shares all the remaining marbles equally among 8 friends. How many marbles does each friend get?",7),
 ("W4","A jacket costs 80 dollars. Its price is reduced by 25 percent, and then a tax of 10 percent is applied to the reduced price. How many dollars do you pay in the end?",66),
 ("W5","Four test scores are 72, 85, 90, and 93. After a fifth test, the average of all five tests is exactly 86. What is the score of the fifth test?",90),
 ("W6","A baker makes 24 muffins every hour. After working for 3 hours he sells 50 muffins, and then he works for 2 more hours making muffins. How many muffins does he have at the end?",70),
 ("W7","Sara reads 15 pages every day. Her book has 270 pages. After reading for 6 days, how many more days does she need to finish the book?",12),
 ("W8","Ken had 95 dollars. He bought 4 notebooks at 6 dollars each and 3 pens at 2 dollars each. How many dollars does he have left?",65),
 ("W9","A rectangular garden is 12 meters long and 7 meters wide. A fence is built all around it, except for a 3-meter-wide gate section where no fence is needed. How many meters of fence are needed?",35),
 ("W10","A class has 28 students. The ratio of boys to girls is 3 to 4. How many girls are there in the class?",16),
 ("W11","A water tank holds 500 liters of water. In the morning 120 liters are used. In the afternoon, half of the remaining water is used. How many liters of water remain in the tank?",190),
 ("W12","Lisa saves 12 dollars per week. After saving for 9 weeks she spends 38 dollars on a game. Then she saves for 4 more weeks. How many dollars does she have at the end?",118),
]
EXAMPLES=[
 "A farmer collects eggs from 7 hens each morning and packs them into cartons of 12. After 5 days he sells 9 cartons. How many eggs does he have left?",
 "A bus drives 45 kilometers per hour for 3 hours, stops, and then drives 30 kilometers per hour for 2 hours. How many kilometers does it cover in total?",
 "A phone costs 240 dollars. Its price drops by 20 percent, and then a coupon removes another 16 dollars. How many dollars does it cost now?",
]
MODULES=[
 "1. How can I simplify the problem so that it is easier to solve?",
 "2. What are the key assumptions underlying this problem?",
 "3. How can I break down this problem into smaller, more manageable parts?",
 "4. Critical Thinking: analyzing the problem from different perspectives, questioning assumptions, and evaluating the evidence or information available.",
 "5. What is the core issue or problem that needs to be addressed?",
 "6. How could I measure progress on this problem?",
 "7. Use Reflective Thinking: step back from the problem and examine assumptions and mental models that may influence problem-solving.",
 "8. Make a list of ideas for solving this problem, and apply them one by one to the problem to see if any progress can be made.",
 "9. Let's think step by step.",
 "10. Let's make a step by step plan and implement it with good notion and explanation.",
]
TAIL="End your response with exactly one line of the form: Thus, the final answer is <number>"
def stage1():
    ex="\n".join(f"- {e}" for e in EXAMPLES)
    mods="\n".join(MODULES)
    sel_prompt=(f"Your task is to select the reasoning modules that are most useful for solving the following type of task.\n\nTask examples (no answers given):\n{ex}\n\nReasoning modules:\n{mods}\n\nSelect the modules useful for this type of task. Reply with only the numbers of the selected modules and a one-line reason for each.")
    sel,dt1=run(sel_prompt,300,tag="stage1-select")
    ada_prompt=(f"Your task is to adapt general reasoning modules so they become specific to the following type of task.\n\nTask examples (no answers given):\n{ex}\n\nSelected modules:\n{sel}\n\nRewrite each selected module as a short instruction that is specific to solving multi-step arithmetic word problems like the examples. Keep the same numbering.")
    ada,dt2=run(ada_prompt,400,tag="stage1-adapt")
    human=('{\n "identify_key_phrases": "List the phrases in the review that carry an opinion.",\n "weigh_evidence": "Compare how strong the positive phrases are against the negative ones.",\n "decide_label": "Choose the sentiment label supported by the stronger evidence."\n}')
    imp_prompt=(f"Your task is to turn adapted reasoning modules into an actionable reasoning structure in JSON format, like this human-written structure for a different task (movie review sentiment classification):\n{human}\n\nAdapted modules for multi-step arithmetic word problems:\n{ada}\n\nWrite a JSON object whose keys are short step names and whose values are one-sentence instructions for what to compute or check at that step, ending with a key that produces the final numeric answer. Output only the JSON object.")
    imp,dt3=run(imp_prompt,450,tag="stage1-implement")
    # extract structure: first { to last }
    s=imp.find("{"); e=imp.rfind("}")
    structure=imp[s:e+1] if (s>=0 and e>s) else imp.strip()[:1200]
    json.dump({"select":sel,"adapt":ada,"implement_raw":imp,"structure_used":structure,"times_s":[dt1,dt2,dt3]},open(os.path.join(OUT,"stage1.json"),"w"),ensure_ascii=False,indent=1)
    print("STAGE1 DONE structure chars",len(structure),flush=True)
    print(structure[:600],flush=True)
    return structure

def build(cond,q,structure):
    if cond=="A":
        return f"{q}\n{TAIL}"
    if cond=="B":
        return f"{q}\nLet's think step by step.\n{TAIL}"
    return (f"Follow the step-by-step reasoning plan in JSON to correctly solve the task. Fill in the values following the keys by reasoning specifically about the task given. Do not simply rephrase the keys.\n\nReasoning structure:\n{structure}\n\nTask: {q}\n{TAIL}")
def score(gen,gold):
    ms=list(re.finditer(r"final answer is\s*\$?\s*(-?[\d,]+(?:\.\d+)?)",gen,re.I))
    fmt=len(ms)>0
    val=None
    if fmt:
        try: val=float(ms[-1].group(1).replace(",",""))
        except: val=None
    return {"extracted":val,"format_ok":fmt,"correct":(val is not None and abs(val-gold)<1e-9)}
def attempt(cond,item,structure,temp,seed,tag):
    pid,q,gold=item
    ntok=450 if cond=="C" else 300
    gen,dt=run(build(cond,q,structure),ntok,temp=temp,seed=seed,tag=tag)
    s=score(gen,gold)
    return {"cond":cond,"id":pid,"gold":gold,"gen":gen,"time_s":dt,**s}
def main():
    structure=stage1()
    results={"items":[(i[0],i[1],i[2]) for i in ITEMS],"structure":structure,"main":[],"sensitivity":[]}
    for cond in ["A","B","C"]:
        for item in ITEMS:
            r=attempt(cond,item,structure,0.0,42,f"main-{cond}-{item[0]}")
            results["main"].append(r)
            print("MAIN",cond,item[0],"OK" if r["correct"] else "WRONG","extr",r["extracted"],"fmt",r["format_ok"],r["time_s"],"s",flush=True)
            json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    sens=[i for i in ITEMS if i[0] in ("W2","W5","W11")]
    for cond in ["B","C"]:
        for seed in range(100,105):
            for item in sens:
                r=attempt(cond,item,structure,0.7,seed,f"sens-{cond}-{seed}-{item[0]}")
                results["sensitivity"].append({"cond":cond,"seed":seed,"id":item[0],"correct":r["correct"],"extracted":r["extracted"],"format_ok":r["format_ok"],"gen":r["gen"],"time_s":r["time_s"]})
                print("SENS",cond,seed,item[0],"OK" if r["correct"] else "WRONG",flush=True)
                json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    json.dump(results,open(os.path.join(OUT,"results.json"),"w"),ensure_ascii=False,indent=1)
    print("DONE",flush=True)
if __name__=="__main__":
    main()
