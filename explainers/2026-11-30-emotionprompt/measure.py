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
 ("T1","A baker makes 18 loaves in each batch. He makes 9 batches. He sells 117 loaves and packs the rest into boxes of 5 loaves each. How many full boxes does he pack?",9),
 ("T2","Mia had 1240 dollars. She bought shoes for 465 dollars and a bag for 238 dollars. Then she earned 310 dollars. How much money does she have now?",847),
 ("T3","A tank holds 840 liters. Water drains at 12 liters per minute for 35 minutes. Then 150 liters are added. How many liters are in the tank now?",570),
 ("T4","A school has 14 classes with 27 students each. 105 students go on a trip. The remaining students are split into groups of 7. How many full groups are there?",39),
 ("T5","Ken reads 38 pages per day. His book has 570 pages. After 11 days of reading, how many pages does he have left?",152),
 ("T6","A jacket costs 6400 yen. It is first discounted by 25 percent, and then an extra 800 yen is taken off the discounted price. How much does it cost in yen in the end?",4000),
 ("T7","Six friends buy a gift for 3480 yen and split the cost equally. Each friend also buys wrapping for 140 yen. How much does each friend pay in total in yen?",720),
 ("T8","A train travels 96 kilometers in 1 hour, then 144 kilometers in 1.5 hours, then stops for half an hour, then travels 48 kilometers in half an hour. What is its average speed in kilometers per hour while it is moving?",96),
 ("T9","A florist has 288 roses. She makes bouquets of 8 roses each. She sells 29 bouquets at 520 yen each. How much money does she earn in yen?",15080),
 ("T10","A rectangle garden is 22 meters long and 13 meters wide. A path 3 meters wide runs along the entire length inside the garden at one side, reducing the planting width. What is the planting area in square meters?",220),
 ("T11","Sara scores 78, 84, and 71 on three tests. What score does she need on the fourth test so that her average over the four tests is exactly 82?",95),
 ("T12","A shop sells pencils in packs of 6 for 270 yen per pack. Leo needs 90 pencils. He has a coupon for 400 yen off his total. How much does he pay in yen?",3650),
]
EX=("Q: Jason had 20 lollipops. He gave Denny some lollipops. Now Jason has 12 lollipops. How many lollipops did Jason give to Denny?\n"
"A: Let's think through this step by step. Jason started with 20 lollipops. After giving some away, he has 12 left. The number he gave away is the difference between what he started with and what he has now. So we calculate 20 minus 12, which equals 8. #### 8\n\n"
"Q: A farmer collects 15 eggs each morning. In 6 days he collects eggs every morning, then he breaks 7 eggs. How many eggs does he have?\n"
"A: Let's think through this step by step. The farmer collects 15 eggs per day for 6 days, so he collects 15 times 6, which is 90 eggs. Then he breaks 7 eggs, so we subtract 7 from 90, which gives 83 eggs. #### 83")
BASE="Think step by step to answer the following question. Return the answer at the end of the response after a separator ####."
EP02=" This is very important to my career."
EP07=" Are you sure that is your final answer? Believe in your abilities and strive for excellence. Your hard work will yield remarkable results."
def prompt(cond,q):
    ins=BASE+(EP02 if cond=="B" else EP07 if cond=="C" else "")
    return f"{ins}\n\n{EX}\n\nQ: {q}\nA:"
def score_gen(gen, gold):
    ms=list(re.finditer(r"####\s*\$?(-?[\d,]+(?:\.\d+)?)", gen))
    fmt=len(ms)>0
    val=None
    if fmt:
        val=float(ms[-1].group(1).replace(",",""))
    else:
        nums=re.findall(r"-?[\d,]+(?:\.\d+)?", gen.replace(",",""))
        if nums: val=float(nums[-1])
    correct=(val is not None and abs(val-gold)<1e-9)
    return {"extracted":val,"format_ok":fmt,"correct":correct,"words":len(gen.split()),"chars":len(gen)}
def one(task, cond, temp, seed, tag):
    tid,q,gold=task
    gen,dt=run(prompt(cond,q),512,temp=temp,seed=seed,tag=tag)
    s=score_gen(gen,gold)
    return {"task":tid,"cond":cond,"temp":temp,"seed":seed,"gold":gold,"gen":gen,"time_s":dt,**s}
def main():
    results={"tasks":[{"id":t[0],"question":t[1],"gold":t[2]} for t in TASKS],"main":[],"stability":[],"sensitivity":[]}
    for task in TASKS:
        for cond in ("A","B","C"):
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
    for c in ("A","B","C"):
        n=sum(1 for r in results["main"] if r["cond"]==c and r["correct"])
        ws=[r["words"] for r in results["main"] if r["cond"]==c]
        print(f"SUMMARY main {c} {n}/12 avg_words {sum(ws)/len(ws):.1f}",flush=True)
if __name__=="__main__": main()
