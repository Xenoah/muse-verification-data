import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
spec=importlib.util.spec_from_file_location("measure", os.path.join(os.path.dirname(os.path.abspath(__file__)),"measure.py"))
# measure.py runs main only under __main__, safe to import
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
OUT=os.path.dirname(os.path.abspath(__file__))
results=json.load(open(os.path.join(OUT,"results_incremental.json")))
results.setdefault("sensitivity",[])
done={(e["task"],e["seed"]) for e in results["sensitivity"]}
tasks={t[0]:t for t in m.TASKS}
for tid in ("T1","T2"):
    task=tasks[tid]
    for seed in range(100,105):
        if (tid,seed) in done: continue
        ra=m.attempt(task, m.ans_prompt(task[1]), 0.7, seed, f"{tid}-sens{seed}-A")
        entry={"task":tid,"seed":seed,"A_correct":ra["correct"],"A_extracted":ra["extracted"],"A_gen":ra["gen"]}
        if not ra["correct"]:
            genr,_=m.run(m.reflect_prompt(task[1], ra["gen"]),160,temp=0.7,seed=seed,tag=f"{tid}-sens{seed}-reflect")
            entry["reflection"]=genr.strip()
            rc=m.attempt(task, m.ans_prompt(task[1], memory=genr.strip()),0.7,seed,f"{tid}-sens{seed}-C")
            entry["C_correct"]=rc["correct"]; entry["C_extracted"]=rc["extracted"]; entry["C_gen"]=rc["gen"]
            rb=m.attempt(task, m.ans_prompt(task[1], retry_note="Your previous attempt at this problem was wrong. Try again and be careful."),0.7,seed,f"{tid}-sens{seed}-B")
            entry["B_correct"]=rb["correct"]; entry["B_extracted"]=rb["extracted"]; entry["B_gen"]=rb["gen"]
        else:
            entry["C_correct"]=None; entry["B_correct"]=None
        results["sensitivity"].append(entry)
        print(tid,"sens",seed,"A",ra["correct"],"B",entry.get("B_correct"),"C",entry.get("C_correct"),flush=True)
        json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
json.dump(results,open(os.path.join(OUT,"results.json"),"w"),ensure_ascii=False,indent=1)
print("DONE",flush=True)
