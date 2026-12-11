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

# (id, full_problem_with_distractor, oracle_problem_without_distractor, gold, distractor_keyword_for_raw_record_only)
TASKS=[
 ("T1","Megan has 5 pieces of candy. Mary has 3 times as much candy as Megan. Mary then adds 10 more pieces of candy to her collection. Max has 1000 more books than Mary. How many pieces of candy does Mary have in total?","Megan has 5 pieces of candy. Mary has 3 times as much candy as Megan. Mary then adds 10 more pieces of candy to her collection. How many pieces of candy does Mary have in total?",25,"1000 more books"),
 ("T2","Sara has 4 boxes with 6 apples in each box. She buys 3 more apples. Her brother Leo has 2 boxes with 50 oranges in each box. How many apples does Sara have now?","Sara has 4 boxes with 6 apples in each box. She buys 3 more apples. How many apples does Sara have now?",27,"oranges"),
 ("T3","Jake saves 15 dollars every week for 6 weeks. He spends 25 dollars on a game. His sister Emma has saved 500 dollars in total. How much money does Jake have left in dollars?","Jake saves 15 dollars every week for 6 weeks. He spends 25 dollars on a game. How much money does Jake have left in dollars?",65,"500 dollars"),
 ("T4","A baker makes 7 trays with 12 muffins on each tray. He sells 29 muffins in the morning and 15 muffins in the afternoon. Another baker in town makes 200 muffins every day. How many muffins are left?","A baker makes 7 trays with 12 muffins on each tray. He sells 29 muffins in the morning and 15 muffins in the afternoon. How many muffins are left?",40,"200 muffins"),
 ("T5","Lily has 3 bags with 20 marbles in each bag. She gives 18 marbles to her friend. Her friend already has 90 marbles of her own. How many marbles does Lily have left?","Lily has 3 bags with 20 marbles in each bag. She gives 18 marbles to her friend. How many marbles does Lily have left?",42,"90 marbles"),
 ("T6","A farmer has 9 rows with 15 trees in each row. He plants 25 more trees. A neighboring farm has 300 trees. How many trees does the farmer have now?","A farmer has 9 rows with 15 trees in each row. He plants 25 more trees. How many trees does the farmer have now?",160,"300 trees"),
 ("T7","A shop sells notebooks for 120 yen each. Saki buys 6 notebooks and pays with a 1000 yen bill. Today the shop also sold 50 pens for 80 yen each. How much change does Saki get in yen?","A shop sells notebooks for 120 yen each. Saki buys 6 notebooks and pays with a 1000 yen bill. How much change does Saki get in yen?",280,"50 pens"),
 ("T8","Ken runs 4 kilometers every day for 5 days. On Sunday he runs 3 extra kilometers. His friend runs 100 kilometers in a month. How many kilometers does Ken run in total?","Ken runs 4 kilometers every day for 5 days. On Sunday he runs 3 extra kilometers. How many kilometers does Ken run in total?",23,"100 kilometers"),
 ("T9","A farmer collects 126 eggs. He packs all of them into boxes that hold 6 eggs each. He sells 9 boxes. He also has 5 empty spare boxes at home. How many boxes of eggs does the farmer keep?","A farmer collects 126 eggs. He packs all of them into boxes that hold 6 eggs each. He sells 9 boxes. How many boxes of eggs does the farmer keep?",12,"spare boxes"),
 ("T10","Yuki scored 18 points in her first game, 24 points in her second game, and 30 points in her third game. In her fourth game, she scores half as many points as in her third game. Her teammate has scored 200 points this season. How many points has Yuki scored in total across the four games?","Yuki scored 18 points in her first game, 24 points in her second game, and 30 points in her third game. In her fourth game, she scores half as many points as in her third game. How many points has Yuki scored in total across the four games?",87,"200 points"),
 ("T11","A rope is 96 meters long. It is cut into 8 equal pieces. A project uses 3 whole pieces. Another rope in the warehouse is 500 meters long. How many meters of rope are used for the project?","A rope is 96 meters long. It is cut into 8 equal pieces. A project uses 3 whole pieces. How many meters of rope are used for the project?",36,"500 meters"),
 ("T12","A water tank holds 500 liters of water. In the morning 120 liters are used, and in the afternoon 80 liters are used. Then 50 liters are added. A neighboring tank holds 900 liters. How many liters of water are in the tank now?","A water tank holds 500 liters of water. In the morning 120 liters are used, and in the afternoon 80 liters are used. Then 50 liters are added. How many liters of water are in the tank now?",350,"900 liters"),
]
def solve_prompt(problem_text):
    return f"Question: {problem_text}\nLet's think step by step. Give your final answer on the last line in the form 'Answer: <number>'."
def s2a_step1_prompt(problem):
    return ("Given the following text by a user, extract the part that is related and useful, so that using that text alone would be good context for providing an accurate and correct answer to the question portion of the text. "
    "Please include the actual question or query that the user is asking. Separate this into two categories labeled with 'Context:' and 'Question:'. Do not solve the problem. Only output the extracted context and question.\n\n"
    f"Text by User: {problem}")
def parse_s2a(gen):
    # combine Context and Question sections if present, else use whole output (first 1200 chars)
    cm=re.search(r"Context:\s*(.*?)(?:\n\s*Question:|$)", gen, flags=re.S)
    qm=re.search(r"Question:\s*(.*)$", gen, flags=re.S)
    if cm and qm:
        return (cm.group(1).strip()+" "+qm.group(1).strip()).strip()
    if cm:
        return cm.group(1).strip()
    # fallback: strip common preambles, use whole
    return gen.strip()[:1500]
def score_gen(gen, gold):
    ms=list(re.finditer(r"Answer:\s*\$?(-?[\d,]+(?:\.\d+)?)", gen))
    fmt=len(ms)>0
    val=None
    if fmt:
        val=float(ms[-1].group(1).replace(",",""))
    else:
        nums=re.findall(r"-?[\d,]+(?:\.\d+)?", gen.replace(",",""))
        if nums: val=float(nums[-1])
    correct=(val is not None and abs(val-gold)<1e-9)
    return {"extracted":val,"format_ok":fmt,"correct":correct}
def one(task, cond, temp, seed, tag):
    tid,full,oracle,gold,kw=task
    if cond=="A":
        gen,dt=run(solve_prompt(full),320,temp=temp,seed=seed,tag=tag)
        s=score_gen(gen,gold)
        return {"task":tid,"cond":cond,"temp":temp,"seed":seed,"gold":gold,"gen":gen,"time_s":dt,"s2a_extracted":None,"distractor_keyword_in_s2a":None,**s}
    elif cond=="O":
        gen,dt=run(solve_prompt(oracle),320,temp=temp,seed=seed,tag=tag)
        s=score_gen(gen,gold)
        return {"task":tid,"cond":cond,"temp":temp,"seed":seed,"gold":gold,"gen":gen,"time_s":dt,"s2a_extracted":None,"distractor_keyword_in_s2a":None,**s}
    else: # B = S2A two-step
        g1,dt1=run(s2a_step1_prompt(full),320,temp=temp,seed=seed,tag=tag+"-step1")
        ext=parse_s2a(g1)
        kw_present = kw.lower() in ext.lower()  # raw data only, not a correctness judgement
        gen,dt2=run(solve_prompt(ext),320,temp=temp,seed=seed,tag=tag+"-step2")
        s=score_gen(gen,gold)
        return {"task":tid,"cond":cond,"temp":temp,"seed":seed,"gold":gold,"gen":gen,"time_s":round(dt1+dt2,1),"s2a_step1_gen":g1,"s2a_extracted":ext,"distractor_keyword_in_s2a":kw_present,**s}
def main():
    results={"tasks":[{"id":t[0],"question":t[1],"oracle":t[2],"gold":t[3]} for t in TASKS],"main":[],"stability":[],"sensitivity":[]}
    for task in TASKS:
        for cond in ("A","B","O"):
            r=one(task,cond,0.0,42,f"{task[0]}-main-{cond}")
            results["main"].append(r)
            print(task[0],cond,"correct" if r["correct"] else "WRONG","extracted",r["extracted"],"fmt",r["format_ok"],"gold",r["gold"],flush=True)
        json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    for tid in ("T2","T9"):
        task=[t for t in TASKS if t[0]==tid][0]
        for rep in range(2):
            for cond in ("A","B"):
                r=one(task,cond,0.0,42,f"{tid}-stab{rep}-{cond}")
                results["stability"].append(r)
                print(tid,"stab",rep,cond,"correct" if r["correct"] else "WRONG",flush=True)
            json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    for tid in ("T2","T9"):
        task=[t for t in TASKS if t[0]==tid][0]
        for s in range(5):
            for cond in ("A","B"):
                r=one(task,cond,0.7,100+s,f"{tid}-sens{s}-{cond}")
                results["sensitivity"].append(r)
                print(tid,"sens",s,cond,"correct" if r["correct"] else "WRONG",flush=True)
            json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    json.dump(results,open(os.path.join(OUT,"results.json"),"w"),ensure_ascii=False,indent=1)
    for c in ("A","B","O"):
        n=sum(1 for r in results["main"] if r["cond"]==c and r["correct"])
        print(f"SUMMARY main {c} {n}/12",flush=True)
if __name__=="__main__": main()
