import subprocess, re, json, time, os
from collections import Counter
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

PROBLEMS=[
 ("Q1","A baker made 6 trays with 8 muffins on each tray. He sold 19 muffins in the morning. How many muffins are left?",29),
 ("Q2","Sara had 45 stickers. She bought 3 packs with 12 stickers in each pack, then gave 17 stickers to her friend. How many stickers does Sara have now?",64),
 ("Q3","A train travels 240 kilometers in 4 hours at a constant speed. How many kilometers does it travel in 7 hours at the same speed?",420),
 ("Q4","Tom has 5 boxes with 14 pencils in each box. He needs 90 pencils for his class. How many more pencils does he need to buy?",20),
 ("Q5","A shop sold 128 shirts in January and 96 shirts in February. The shirts were packed equally into 8 boxes for storage counting. How many shirts are there per box on average for the two months combined?",28),
 ("Q6","Maria reads 15 pages every day. Her book has 315 pages. After reading for 12 days, how many pages are left unread?",135),
 ("Q7","A farmer collects 9 baskets with 16 eggs in each basket. 23 eggs break on the way to market. How many unbroken eggs remain?",121),
 ("Q8","Leo saved 35 dollars each month for 6 months. He then spent 148 dollars on a bike. How much money does Leo have left?",62),
 ("Q9","A classroom has 7 rows with 9 chairs in each row. 54 students are seated. How many chairs are empty?",9),
 ("Q10","Nina bought 4 notebooks for 6 dollars each and 3 pens for 4 dollars each. She paid with a 50 dollar bill. How much change does she get?",14),
 ("Q11","A water tank holds 500 liters. In the morning 137 liters are used, and in the afternoon another 158 liters are used. How many liters remain in the tank?",205),
 ("Q12","Ken runs 8 kilometers every day for 13 days, and then 6 kilometers every day for 5 more days. How many kilometers did Ken run in total?",134),
]
def gen_prompt(q):
    return f"Solve this problem. Explain your reasoning step by step in plain sentences, and state the final result inside your last sentence. Do not use any special answer format.\n\nProblem: {q}"
def extract_number(gen):
    # numbers in text; prefer numbers in the last sentence
    sents=[s for s in re.split(r"[.\n]", gen) if s.strip()]
    for s in reversed(sents):
        nums=re.findall(r"-?\d+(?:\.\d+)?", s.replace(",",""))
        if nums:
            v=float(nums[-1]); return int(v) if v==int(v) else v
    return None
def usc_prompt(q, cands):
    letters="ABCDE"
    body="\n\n".join(f"Response {letters[i]}:\n{c}" for i,c in enumerate(cands))
    return f"Problem: {q}\n\nBelow are {len(cands)} different responses to the same problem.\n\n{body}\n\nSelect the response that is most consistent with the other responses. Consistency means its final result agrees with what most responses conclude. Reply with exactly one letter (A, B, C, D or E) and nothing else."
def parse_usc(gen):
    m=re.search(r"\b([A-E])\b", gen.strip())
    return m.group(1) if m else None

results={"problems":[]}
for qid,q,gold in PROBLEMS:
    entry={"id":qid,"q":q,"gold":gold}
    g,dt=run(gen_prompt(q),180,0.0,42,tag=f"greedy-{qid}")
    entry["greedy"]={"gen":g,"extracted":extract_number(g),"time_s":dt}
    entry["greedy"]["correct"]=entry["greedy"]["extracted"]==gold
    samples=[]
    for seed in [100,101,102,103,104]:
        g,dt=run(gen_prompt(q),180,0.7,seed,tag=f"sample-{qid}-s{seed}")
        samples.append({"seed":seed,"gen":g,"extracted":extract_number(g),"time_s":dt,"correct":extract_number(g)==gold})
    entry["samples"]=samples
    entry["random"]={"correct":samples[0]["correct"],"extracted":samples[0]["extracted"]}
    vals=[s["extracted"] for s in samples if s["extracted"] is not None]
    if vals:
        top=Counter(vals).most_common()
        best=top[0][0]
        entry["sc"]={"extracted":best,"correct":best==gold,"votes":dict((str(k),v) for k,v in Counter(vals).items())}
    else:
        entry["sc"]={"extracted":None,"correct":False,"votes":{}}
    cands=[s["gen"] for s in samples]
    g,dt=run(usc_prompt(q,cands),40,0.0,42,tag=f"usc-{qid}")
    letter=parse_usc(g)
    idx="ABCDE".find(letter) if letter else -1
    entry["usc"]={"gen":g,"letter":letter,"chosen_extracted":samples[idx]["extracted"] if idx>=0 else None,"time_s":dt}
    entry["usc"]["correct"]=(idx>=0 and samples[idx]["extracted"]==gold)
    results["problems"].append(entry)
    json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    print(qid,"greedy",entry["greedy"]["correct"],"sc",entry["sc"]["correct"],"usc",entry["usc"]["correct"],flush=True)
# sensitivity: reversed order USC for Q1..Q4
sens=[]
for entry in results["problems"][:4]:
    cands=[s["gen"] for s in entry["samples"]]
    rev=list(reversed(cands))
    g,dt=run(usc_prompt(entry["q"],rev),40,0.0,42,tag=f"usc-rev-{entry['id']}")
    letter=parse_usc(g)
    idx_rev="ABCDE".find(letter) if letter else -1
    orig_idx=4-idx_rev if idx_rev>=0 else -1
    chosen=entry["samples"][orig_idx]["extracted"] if orig_idx>=0 else None
    sens.append({"id":entry["id"],"letter_rev":letter,"chosen_extracted":chosen,"correct":chosen==entry["gold"],"same_choice_as_forward": chosen==entry["usc"]["chosen_extracted"],"time_s":dt,"gen":g})
    print("sens",entry["id"],sens[-1],flush=True)
results["sensitivity_reversed"]=sens
json.dump(results,open(os.path.join(OUT,"results.json"),"w"),ensure_ascii=False,indent=1)
P=results["problems"]
print("Greedy",sum(p["greedy"]["correct"] for p in P),"/",len(P))
print("Random",sum(p["random"]["correct"] for p in P),"/",len(P))
print("SC",sum(p["sc"]["correct"] for p in P),"/",len(P))
print("USC",sum(p["usc"]["correct"] for p in P),"/",len(P))
print("DONE")
