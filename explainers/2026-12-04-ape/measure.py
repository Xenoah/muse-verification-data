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

VAL=[
 ("V1","A shop has 3 bags with 14 candies in each bag. The shopkeeper gives 9 candies to a customer. How many candies are left?",33),
 ("V2","A bus starts with 48 passengers. At the first stop 17 passengers get off and 12 passengers get on. How many passengers are on the bus now?",43),
 ("V3","Sara has 5 boxes with 12 pencils in each box. She buys 8 more pencils. How many pencils does she have in total?",68),
 ("V4","Tom reads 15 pages every day for 6 days. His book has 100 pages. How many pages has he not read yet?",10),
 ("V5","A baker makes 24 muffins and packs them into boxes of 6 muffins each. He sells 3 boxes. How many boxes are left?",1),
 ("V6","Ken runs 4 laps of 400 meters each and then runs 350 more meters. How many meters did he run in total?",1950),
]
TEST=[
 ("T1","A library has 4 shelves with 18 books on each shelf. A librarian removes 13 books. How many books are left?",59),
 ("T2","A hall is set up with 9 rows of 7 chairs. Then 5 chairs are removed because they are broken. How many chairs remain?",58),
 ("T3","A farmer collects 120 eggs and packs them into cartons of 12 eggs each. He sells 7 cartons. How many cartons are left?",3),
 ("T4","A class has 28 students and 4 students are absent today. Each student who is present gets 3 stickers. How many stickers are handed out?",72),
 ("T5","A train travels 45 kilometers per hour for 3 hours and then travels 20 more kilometers. How many kilometers did it travel in total?",155),
 ("T6","Mia saves 250 coins every week for 4 weeks. She then spends 375 coins. How many coins does she have left?",625),
 ("T7","A theater has 15 rows with 16 seats in each row. At a show, 37 seats are empty. How many seats are occupied?",203),
 ("T8","A water tank holds 500 liters. In the morning 125 liters are used and in the afternoon 175 liters are used. How many liters are left?",200),
 ("T9","A store has 6 packs with 8 batteries in each pack. A customer buys 19 batteries. How many batteries are left?",29),
 ("T10","A party has 8 pizzas cut into 8 slices each. The guests eat 41 slices. How many slices are left?",23),
 ("T11","A school has three grades with 120, 115 and 90 students. Today 17 students are absent. How many students are present today?",308),
 ("T12","A rectangular garden is 12 meters long and 9 meters wide. A path uses up 18 square meters of its area. How many square meters are left for planting?",90),
]
CANDS={
 "C0":None,
 "C1":"Let's think step by step.",
 "C2":"Let's work this out in a step by step way to be sure we have the right answer.",
 "C3":"Solve this problem carefully, checking each calculation before giving the final answer.",
 "C4":"Break the problem into smaller parts, solve each part in order, then combine the results.",
}
def build(cid, q):
    instr=CANDS[cid]
    tail="Give the final answer in the form 'Final answer: <number>'."
    if instr is None:
        return f"Problem: {q}\n{tail}"
    return f"{instr}\n\nProblem: {q}\n{tail}"
def score(gen, gold):
    ms=list(re.finditer(r"Final answer:\s*(-?\d+)", gen))
    fmt=len(ms)>0
    val=int(ms[-1].group(1)) if fmt else None
    nums=re.findall(r"-?\d+", gen)
    val_loose=int(nums[-1]) if nums else None
    return {"extracted":val,"extracted_loose":val_loose,"format_ok":fmt,"correct":(val==gold),"correct_loose":(val_loose==gold)}
def attempt(cid, item, temp, seed, tag):
    pid,q,gold=item
    gen,dt=run(build(cid,q), 220, temp=temp, seed=seed, tag=tag)
    s=score(gen, gold)
    return {"candidate":cid,"id":pid,"gold":gold,"gen":gen,"time_s":dt,**s}
def main():
    results={"val_problems":VAL,"test_problems":TEST,"candidates":CANDS,"validation":[],"test":[],"sensitivity":[]}
    # validation: all 5 candidates x 6
    for cid in CANDS:
        for item in VAL:
            r=attempt(cid,item,0.0,42,f"val-{cid}-{item[0]}")
            results["validation"].append(r)
            print("VAL",cid,item[0],"OK" if r["correct"] else "WRONG","extr",r["extracted"],flush=True)
            json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    # local selection
    scores={}
    for cid in CANDS:
        scores[cid]=sum(1 for r in results["validation"] if r["candidate"]==cid and r["correct"])
    best=max(sorted(CANDS.keys()), key=lambda c: scores[c])
    results["val_scores"]=scores; results["local_selected"]=best
    print("VAL SCORES",scores,"SELECTED",best,flush=True)
    test_cands=["C0","C1","C2"]
    if best not in test_cands: test_cands.append(best)
    results["test_candidates"]=test_cands
    for cid in test_cands:
        for item in TEST:
            r=attempt(cid,item,0.0,42,f"test-{cid}-{item[0]}")
            results["test"].append(r)
            print("TEST",cid,item[0],"OK" if r["correct"] else "WRONG","extr",r["extracted"],flush=True)
            json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    sens_items=[t for t in TEST if t[0] in ("T1","T5","T9")]
    for cid in ["C0","C1","C2"]:
        for seed in range(100,105):
            for item in sens_items:
                r=attempt(cid,item,0.7,seed,f"sens-{cid}-{seed}-{item[0]}")
                results["sensitivity"].append({"candidate":cid,"seed":seed,"id":item[0],"correct":r["correct"],"correct_loose":r["correct_loose"],"extracted":r["extracted"],"format_ok":r["format_ok"],"gen":r["gen"]})
                print("SENS",cid,seed,item[0],"OK" if r["correct"] else "WRONG",flush=True)
                json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    json.dump(results,open(os.path.join(OUT,"results.json"),"w"),ensure_ascii=False,indent=1)
    print("DONE selected=",best,flush=True)
if __name__=="__main__":
    main()
