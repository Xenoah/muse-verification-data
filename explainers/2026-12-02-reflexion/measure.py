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

# id, question, gold numeric (as string normalized)
TASKS=[
 ("T1","A shop sells pencils in packs of 6. Mina needs 48 pencils for her class. Each pack costs 240 yen. She also buys one notebook for 300 yen, which is not part of the pencil count. How much does she pay in total, in yen?", "2220"),
 ("T2","A train travels 180 km in 2 hours, then 90 km in 1 hour. A bus on another route travels 50 km. What is the train's average speed over the whole train journey, in km per hour? Give only the number.", "90"),
 ("T3","Ken had 5 boxes with 12 candies each. He gave 18 candies to friends, then bought 2 more boxes with 12 candies each. How many candies does he have now?", "66"),
 ("T4","A tank holds 2.5 liters of water. It is filled with cups of 250 milliliters each. How many cups are needed to fill the tank completely?", "10"),
 ("T5","Sara reads 15 pages per day. Her book has 240 pages, but 30 pages are an appendix she will not read. In how many days will she finish the part she plans to read?", "14"),
 ("T6","A rectangle is 8 cm wide and 3 times as long as it is wide. What is its perimeter, in cm?", "64"),
 ("T7","Tom buys 4 shirts at 1200 yen each. He has a coupon for 1000 yen off the total. He pays with a 5000 yen bill. How much change does he get, in yen?", "1200"),
 ("T8","There are 7 red pens, 5 blue pens, and 8 black pens in a box. Lisa takes out all the blue pens, then adds 4 more red pens. How many pens are in the box now?", "19"),
 ("T9","A baker makes 9 trays with 16 muffins each. He sells 97 muffins in the morning. How many muffins are left?", "47"),
 ("T10","Yuki saves 350 yen per week. She wants a 4200 yen game. She already has 700 yen saved from before. In how many weeks will she have enough, counting only future weekly savings?", "10"),
 ("T11","A rope is 3 meters long. It is cut into pieces of 20 cm each. One piece is thrown away because it is damaged. How many usable pieces remain?", "14"),
 ("T12","In a class of 36 students, one third are girls who wear glasses. Half of the students are girls. How many girls wear glasses?", "6"),
]
INSTR="Solve the problem step by step briefly, then return the final numeric answer at the end of the response after a separator ####. Write the answer as a plain number with no units and no commas."
def ans_prompt(q, memory=None, retry_note=None):
    pre=""
    if memory: pre+=f"Memory from a previous failed attempt (reflection): {memory}\n\n"
    if retry_note: pre+=f"{retry_note}\n\n"
    return f"{pre}{INSTR}\n\nProblem: {q}"
def reflect_prompt(q, prev_gen):
    return (f"You previously tried to solve the problem below and your answer was WRONG. Do NOT solve it again yet. "
            f"Write a short reflection in 2-3 sentences: what mistake did you probably make, and what should you do differently next time? "
            f"Do not state a final numeric answer in the reflection.\n\nProblem: {q}\n\nYour previous attempt:\n{prev_gen[:1200]}")
def score(gen, gold):
    ms=list(re.finditer(r"####\s*\$?([\-0-9][0-9,]*(?:\.[0-9]+)?)", gen))
    fmt=len(ms)>0
    val=ms[-1].group(1).replace(",","") if fmt else None
    if val and val.endswith(".0"): val=val[:-2]
    return {"extracted":val,"format_ok":fmt,"correct":(val==gold),"words":len(gen.split())}
def attempt(task, prompt, temp, seed, tag):
    tid,q,gold=task
    gen,dt=run(prompt,256,temp=temp,seed=seed,tag=tag)
    s=score(gen,gold)
    return {"task":tid,"gold":gold,"gen":gen,"time_s":dt,**s}
def main():
    results={"tasks":[{"id":t[0],"question":t[1],"gold":t[2]} for t in TASKS],"main":[],"reflections":{},"sensitivity":[]}
    failed=[]
    for task in TASKS:
        tid=task[0]
        r=attempt(task, ans_prompt(task[1]), 0.0, 42, f"{tid}-A")
        r["cond"]="A"; results["main"].append(r)
        print(tid,"A","OK" if r["correct"] else "WRONG","extr",r["extracted"],"fmt",r["format_ok"],"gold",task[2],flush=True)
        if not r["correct"]: failed.append((task,r))
        json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    # B and C for failed
    for task, ra in failed:
        tid=task[0]
        rb=attempt(task, ans_prompt(task[1], retry_note="Your previous attempt at this problem was wrong. Try again and be careful."), 0.0, 42, f"{tid}-B")
        rb["cond"]="B"; results["main"].append(rb)
        print(tid,"B","OK" if rb["correct"] else "WRONG","extr",rb["extracted"],flush=True)
        genr,dtr=run(reflect_prompt(task[1], ra["gen"]), 160, temp=0.0, seed=42, tag=f"{tid}-reflect")
        refl=genr.strip()
        results["reflections"][tid]=refl
        print(tid,"REFLECT:",refl[:200].replace("\n"," "),flush=True)
        rc=attempt(task, ans_prompt(task[1], memory=refl), 0.0, 42, f"{tid}-C")
        rc["cond"]="C"; results["main"].append(rc)
        print(tid,"C","OK" if rc["correct"] else "WRONG","extr",rc["extracted"],flush=True)
        json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    # Sensitivity: first 2 failed tasks, temp 0.7, 5 samples: initial -> if wrong, reflect -> retry C; also B retry count
    sens_tasks=[t for t,_ in failed[:2]]
    for task in sens_tasks:
        tid=task[0]
        for seed in range(100,105):
            ra=attempt(task, ans_prompt(task[1]), 0.7, seed, f"{tid}-sens{seed}-A")
            entry={"task":tid,"seed":seed,"A_correct":ra["correct"],"A_extracted":ra["extracted"],"A_gen":ra["gen"]}
            if not ra["correct"]:
                genr,_=run(reflect_prompt(task[1], ra["gen"]),160,temp=0.7,seed=seed,tag=f"{tid}-sens{seed}-reflect")
                entry["reflection"]=genr.strip()
                rc=attempt(task, ans_prompt(task[1], memory=genr.strip()),0.7,seed,f"{tid}-sens{seed}-C")
                entry["C_correct"]=rc["correct"]; entry["C_extracted"]=rc["extracted"]; entry["C_gen"]=rc["gen"]
                rb=attempt(task, ans_prompt(task[1], retry_note="Your previous attempt at this problem was wrong. Try again and be careful."),0.7,seed,f"{tid}-sens{seed}-B")
                entry["B_correct"]=rb["correct"]; entry["B_extracted"]=rb["extracted"]; entry["B_gen"]=rb["gen"]
            else:
                entry["C_correct"]=None; entry["B_correct"]=None
            results["sensitivity"].append(entry)
            print(tid,"sens",seed,"A",ra["correct"],"B",entry.get("B_correct"),"C",entry.get("C_correct"),flush=True)
            json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    json.dump(results,open(os.path.join(OUT,"results.json"),"w"),ensure_ascii=False,indent=1)
    print("DONE",flush=True)
if __name__=="__main__":
    main()
