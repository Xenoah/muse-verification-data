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
TASKS=[
 ("T1","A baker makes 24 muffins in each batch. He makes 7 batches on Monday. He sells 138 muffins on Monday and packs the rest equally into 6 boxes. How many muffins are in each box?",5),
 ("T2","Sara had 850 dollars. She bought a bike for 379 dollars and a helmet for 86 dollars. Then she earned 145 dollars. How much money does she have now?",530),
 ("T3","A tank holds 960 liters. Water drains at 15 liters per minute for 24 minutes. Then 130 liters are added. How many liters are in the tank now?",730),
 ("T4","A school has 13 classes with 28 students each. 97 students go on a trip. The remaining students are split into groups of 9. How many full groups are there?",29),
 ("T5","Tom reads 45 pages per day. His book has 612 pages. After 9 days of reading, how many pages does he have left?",207),
 ("T6","A jacket costs 4800 yen. It is first discounted by 25 percent, and then an extra 600 yen is taken off the discounted price. How much does it cost in yen in the end?",3000),
 ("T7","Five friends buy a gift for 2750 yen and split the cost equally. Each friend also buys wrapping for 130 yen. How much does each friend pay in total in yen?",680),
 ("T8","A train travels 84 kilometers in 1 hour, then 126 kilometers in 1.5 hours, then stops for half an hour, then travels 42 kilometers in half an hour. What is its average speed in kilometers per hour while it is moving?",84),
 ("T9","A florist has 315 roses. She makes bouquets of 9 roses each. She sells 27 bouquets at 450 yen each. How much money does she earn in yen?",12150),
 ("T10","A rectangle garden is 18 meters long and 11 meters wide. A path 2 meters wide runs along the entire length inside the garden at one side, reducing the planting width. What is the planting area in square meters?",162),
 ("T11","Ken scores 72, 85, and 68 on three tests. What score does he need on the fourth test so that his average over the four tests is exactly 80?",95),
 ("T12","A shop sells pencils in packs of 8 for 320 yen per pack. Mia needs 104 pencils. She has a coupon for 500 yen off her total. How much does she pay in yen?",3660),
]
EX_COT=("Q: Jason had 20 lollipops. He gave Denny some lollipops. Now Jason has 12 lollipops. How many lollipops did Jason give to Denny?\n"
"A: Let's think through this step by step. Jason started with 20 lollipops. After giving some away, he has 12 left. The number he gave away is the difference between what he started with and what he has now. So we calculate 20 minus 12, which equals 8. #### 8\n\n"
"Q: A farmer collects 15 eggs each morning. In 6 days he collects eggs every morning, then he breaks 7 eggs. How many eggs does he have?\n"
"A: Let's think through this step by step. The farmer collects 15 eggs per day for 6 days, so he collects 15 times 6, which is 90 eggs. Then he breaks 7 eggs, so we subtract 7 from 90, which gives 83 eggs. #### 83")
EX_COD=("Q: Jason had 20 lollipops. He gave Denny some lollipops. Now Jason has 12 lollipops. How many lollipops did Jason give to Denny?\n"
"A: 20 - x = 12; x = 8 #### 8\n\n"
"Q: A farmer collects 15 eggs each morning. In 6 days he collects eggs every morning, then he breaks 7 eggs. How many eggs does he have?\n"
"A: 15 x 6 = 90; 90 - 7 = 83 #### 83")
def prompt_a(q):
    return f"Think step by step to answer the following question. Return the answer at the end of the response after a separator ####.\n\n{EX_COT}\n\nQ: {q}\nA:"
def prompt_b(q):
    return f"Think step by step, but only keep a minimum draft for each thinking step, with 5 words at most. Return the answer at the end of the response after a separator ####.\n\n{EX_COD}\n\nQ: {q}\nA:"
def score_gen(gen, gold):
    ms=list(re.finditer(r"####\s*\$?(-?[\d,]+(?:\.\d+)?)", gen))
    fmt=len(ms)>0
    val=None
    if fmt:
        val=float(ms[-1].group(1).replace(",",""))
    else:
        m2=list(re.finditer(r"Answer:\s*\$?(-?[\d,]+(?:\.\d+)?)", gen))
        if m2: val=float(m2[-1].group(1).replace(",",""))
        else:
            nums=re.findall(r"-?[\d,]+(?:\.\d+)?", gen.replace(",",""))
            if nums: val=float(nums[-1])
    correct=(val is not None and abs(val-gold)<1e-9)
    words=len(gen.split())
    return {"extracted":val,"format_ok":fmt,"correct":correct,"words":words,"chars":len(gen)}
def one(task, cond, temp, seed, tag):
    tid,q,gold=task
    p = prompt_a(q) if cond=="A" else prompt_b(q)
    gen,dt=run(p,512,temp=temp,seed=seed,tag=tag)
    s=score_gen(gen,gold)
    return {"task":tid,"cond":cond,"temp":temp,"seed":seed,"gold":gold,"gen":gen,"time_s":dt,**s}
def main():
    results={"tasks":[{"id":t[0],"question":t[1],"gold":t[2]} for t in TASKS],"main":[],"stability":[],"sensitivity":[]}
    for task in TASKS:
        for cond in ("A","B"):
            r=one(task,cond,0.0,42,f"{task[0]}-main-{cond}")
            results["main"].append(r)
            print(task[0],cond,"correct" if r["correct"] else "WRONG","extracted",r["extracted"],"fmt",r["format_ok"],"words",r["words"],"gold",r["gold"],flush=True)
        json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    for tid in ("T2","T9"):
        task=[t for t in TASKS if t[0]==tid][0]
        for rep in range(2):
            for cond in ("A","B"):
                r=one(task,cond,0.0,42,f"{tid}-stab{rep}-{cond}")
                results["stability"].append(r)
                print(tid,"stab",rep,cond,"correct" if r["correct"] else "WRONG","words",r["words"],flush=True)
            json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    for tid in ("T2","T9"):
        task=[t for t in TASKS if t[0]==tid][0]
        for s in range(5):
            for cond in ("A","B"):
                r=one(task,cond,0.7,100+s,f"{tid}-sens{s}-{cond}")
                results["sensitivity"].append(r)
                print(tid,"sens",s,cond,"correct" if r["correct"] else "WRONG","words",r["words"],flush=True)
            json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    json.dump(results,open(os.path.join(OUT,"results.json"),"w"),ensure_ascii=False,indent=1)
    for c in ("A","B"):
        n=sum(1 for r in results["main"] if r["cond"]==c and r["correct"])
        ws=[r["words"] for r in results["main"] if r["cond"]==c]
        print(f"SUMMARY main {c} {n}/12 avg_words {sum(ws)/len(ws):.1f}",flush=True)
if __name__=="__main__": main()
