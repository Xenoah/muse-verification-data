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
    full=f"<|im_start|>system\nYou are a helpful assistant. Follow the requested output format exactly.<|im_end|>\n<|im_start|>user\n{user_prompt}<|im_end|>\n<|im_start|>assistant\n"
    t0=time.time()
    r=subprocess.run([BIN,"-m",MODEL,"-p",full,"-n",str(n_tokens),"--temp",str(temp),"--seed",str(seed),"-t","4","--no-display-prompt"],capture_output=True,text=True,errors="replace",timeout=900,stdin=subprocess.DEVNULL)
    gen=extract(r.stdout, full)
    dt=round(time.time()-t0,1)
    RAW.append({"tag":tag,"prompt":user_prompt,"temp":temp,"seed":seed,"gen":gen,"time_s":dt})
    json.dump(RAW,open(os.path.join(OUT,"raw_outputs.json"),"w"),ensure_ascii=False,indent=1)
    return gen, dt

KB={
 "the glass orchard":"The Glass Orchard is a 2019 fictional drama film. It was directed by Lena Marlowe. The film tells the story of a family that runs an orchard made famous by a glass greenhouse.",
 "lena marlowe":"Lena Marlowe is a fictional film director. She was born in Kestrel Bay. She studied painting before turning to cinema.",
 "salt and cinder":"Salt and Cinder is a 2017 fictional novel. It was written by Tomas Rey. The novel is set in a coastal salt-mining town.",
 "tomas rey":"Tomas Rey is a fictional novelist. He was born in Port Ansel. He worked as a lighthouse keeper for ten years.",
 "the hollow meridian":"The Hollow Meridian is a 2020 fictional science fiction film. It was directed by Priya Nandakumar. The film follows a cartographer who maps a shifting desert.",
 "priya nandakumar":"Priya Nandakumar is a fictional film director. She was born in Velora City. She began her career as an editor of travel documentaries.",
 "brassfield instruments":"Brassfield Instruments is a fictional company that makes weather instruments. It was founded by Otto Lindqvist. The company is known for its brass barometers.",
 "otto lindqvist":"Otto Lindqvist is a fictional inventor and company founder. He was born in Harnwick. He built his first barometer at age fourteen.",
 "the night ferryman":"The Night Ferryman is a 2015 fictional novel. It was written by Ada Kowalczyk. The novel follows a ferryman who rows passengers across a river at night.",
 "ada kowalczyk":"Ada Kowalczyk is a fictional novelist. She was born in Tarnobrzeg Vale. She previously worked as a river guide.",
 "copperline railway":"The Copperline Railway is a fictional railway line. It was designed by the engineer Marco Bellandi. The line carries copper ore from mountain mines to the coast.",
 "marco bellandi":"Marco Bellandi is a fictional railway engineer. He was born in San Corvino. He also designed two mountain tunnels.",
 "the paper observatory":"The Paper Observatory is a 2021 fictional documentary film. It was directed by June Castellan. The film is about amateur astronomers who keep paper star charts.",
 "june castellan":"June Castellan is a fictional film director. She was born in Aldermere. She trained as a school teacher before making films.",
 "frostvale brewery":"Frostvale Brewery is a fictional brewery. It was founded by Ingrid Halvorsen. The brewery is known for a dark winter ale.",
 "ingrid halvorsen":"Ingrid Halvorsen is a fictional brewer and company founder. She was born in Skagen Hollow. She learned brewing from her grandfather.",
 "the amber cartographer":"The Amber Cartographer is a 2018 fictional novel. It was written by Felix Arnaud. The novel is about a mapmaker who trades in amber maps.",
 "felix arnaud":"Felix Arnaud is a fictional novelist. He was born in Montclair Sur. He collected antique maps as a hobby.",
 "silverpine studios":"Silverpine Studios is a fictional film studio. It was founded by Rosa Delgado. The studio specialises in stop-motion animation.",
 "rosa delgado":"Rosa Delgado is a fictional studio founder. She was born in Puerto Loma. She began as a puppet maker.",
 # demo entities (not in test)
 "the iron garden":"The Iron Garden is a 2016 fictional novel. It was written by Helen Voss. The novel is about a gardener in a city of metal trees.",
 "helen voss":"Helen Voss is a fictional novelist. She was born in Dunmore. She worked as a botanist.",
}
TEST=[
 ("Q1","In which town was the director of the film The Glass Orchard born?","Kestrel Bay"),
 ("Q2","In which town was the author of the novel Salt and Cinder born?","Port Ansel"),
 ("Q3","In which city was the director of the film The Hollow Meridian born?","Velora City"),
 ("Q4","In which town was the founder of Brassfield Instruments born?","Harnwick"),
 ("Q5","In which town was the author of the novel The Night Ferryman born?","Tarnobrzeg Vale"),
 ("Q6","In which town was the engineer who designed the Copperline Railway born?","San Corvino"),
 ("Q7","In which town was the director of the documentary The Paper Observatory born?","Aldermere"),
 ("Q8","In which town was the founder of Frostvale Brewery born?","Skagen Hollow"),
 ("Q9","In which town was the author of the novel The Amber Cartographer born?","Montclair Sur"),
 ("Q10","In which town was the founder of Silverpine Studios born?","Puerto Loma"),
]
def norm(s):
    return re.sub(r"[^a-z0-9 ]","", (s or "").lower()).strip()
def get_answer(gen):
    ms=list(re.finditer(r"[Tt]he answer is[:\s]*([A-Za-z][A-Za-z ]+)",gen))
    if ms: return ms[-1].group(1).strip().rstrip(".")
    ms=list(re.finditer(r"Finish\[([^\]]+)\]",gen))
    if ms: return ms[-1].group(1).strip()
    return None
def score(gen,gold):
    a=get_answer(gen)
    if a is None: return None,False
    return a, norm(a)==norm(gold)

DEMO_REACT="""Example:
Question: In which town was the author of the novel The Iron Garden born?
Thought 1: I need to find who wrote The Iron Garden, then find where that person was born.
Action 1: Search[The Iron Garden]
Observation 1: The Iron Garden is a 2016 fictional novel. It was written by Helen Voss. The novel is about a gardener in a city of metal trees.
Thought 2: The author is Helen Voss. Now I need to search for Helen Voss to find her birthplace.
Action 2: Search[Helen Voss]
Observation 2: Helen Voss is a fictional novelist. She was born in Dunmore. She worked as a botanist.
Thought 3: Helen Voss was born in Dunmore, so I can finish.
Action 3: Finish[Dunmore]
The answer is Dunmore"""

def cot_prompt(q):
    return f"Question: {q}\nThink step by step, then end your response with exactly one line of the form: The answer is <answer>"

def react_step_prompt(q, traj, with_thought=True):
    if with_thought:
        fmt="Respond with exactly two lines:\nThought N: <your reasoning about what to do next>\nAction N: Search[<entity>] or Finish[<answer>]\nWhen you finish, also add a line: The answer is <answer>"
    else:
        fmt="Respond with exactly one line:\nAction N: Search[<entity>] or Finish[<answer>]\nWhen you finish, also add a line: The answer is <answer>"
    base=f"You can search a knowledge base. Available actions: Search[entity] returns a short passage about that entity. Finish[answer] ends the task.\n{DEMO_REACT if with_thought else ''}\n\nNow solve this question.\nQuestion: {q}\n{fmt}\n"
    if traj:
        base+= "\nSo far:\n"+traj+"\nContinue with the next step number."
    return base

def run_react(qid,q,gold,temp,seed,with_thought=True):
    traj=""
    total_time=0.0
    steps=[]
    for step in range(1,6):
        gen,dt=run(react_step_prompt(q,traj,with_thought),120,temp,seed,tag=f"react-{'B' if with_thought else 'C'}-{qid}-step{step}-t{temp}-s{seed}")
        total_time+=dt
        # truncate generation to first Thought/Action block
        lines=[l for l in gen.split("\n") if l.strip()]
        kept=[]
        for l in lines:
            kept.append(l.strip())
            if re.match(r"Action\s*\d+\s*:",l.strip()):
                break
            if len(kept)>=3:
                break
        block="\n".join(kept)
        steps.append({"step":step,"gen":gen,"kept":block,"time_s":dt})
        m=re.search(r"Finish\[([^\]]+)\]",block)
        if m:
            ans=m.group(1).strip()
            traj=(traj+"\n"+block).strip()
            return {"id":qid,"gold":gold,"extracted":ans,"correct":norm(ans)==norm(gold),"trajectory":traj,"steps":steps,"time_s":round(total_time,1),"finished":True}
        m=re.search(r"Search\[([^\]]+)\]",block)
        if m:
            ent=m.group(1).strip()
            obs=KB.get(norm(ent))
            if obs is None:
                # suggest similar entities
                sim=[k for k in KB if any(w in k for w in norm(ent).split() if len(w)>3)][:5]
                obs=f"No page found for {ent}. Similar entities: {', '.join(sim) if sim else 'none'}."
            traj=(traj+"\n"+block+f"\nObservation {step}: {obs}").strip()
            continue
        # no parseable action: append raw block and continue (counts as format issue)
        traj=(traj+"\n"+block).strip()
    # ran out of steps: try to extract answer from trajectory
    a=get_answer(traj)
    return {"id":qid,"gold":gold,"extracted":a,"correct":(a is not None and norm(a)==norm(gold)),"trajectory":traj,"steps":steps,"time_s":round(total_time,1),"finished":False}

results={}
# Condition A: CoT only
rowsA=[]
for qid,q,gold in TEST:
    gen,dt=run(cot_prompt(q),250,0.0,42,tag=f"main-A-{qid}")
    a,ok=score(gen,gold)
    rowsA.append({"id":qid,"q":q,"gold":gold,"extracted":a,"correct":ok,"gen":gen,"time_s":dt})
    json.dump({"A":rowsA},open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
results["A"]=rowsA
# Condition B: ReAct
rowsB=[]
for qid,q,gold in TEST:
    r=run_react(qid,q,gold,0.0,42,True); r["q"]=q
    rowsB.append(r)
    json.dump({"A":rowsA,"B":rowsB},open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
results["B"]=rowsB
# Condition C: Act only (reference)
rowsC=[]
for qid,q,gold in TEST:
    r=run_react(qid,q,gold,0.0,42,False); r["q"]=q
    rowsC.append(r)
    json.dump({"A":rowsA,"B":rowsB,"C":rowsC},open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
results["C"]=rowsC
# Sensitivity: Q1,Q3,Q7 x A,B x 5 samples temp 0.7
sens=[]
for qid in ["Q1","Q3","Q7"]:
    q,gold=[(x[1],x[2]) for x in TEST if x[0]==qid][0]
    for cond in ["A","B"]:
        for seed in [100,101,102,103,104]:
            if cond=="A":
                gen,dt=run(cot_prompt(q),250,0.7,seed,tag=f"sens-A-{qid}-s{seed}")
                a,ok=score(gen,gold)
                sens.append({"id":qid,"cond":cond,"seed":seed,"gold":gold,"extracted":a,"correct":ok,"gen":gen,"time_s":dt})
            else:
                r=run_react(qid,q,gold,0.7,seed,True)
                sens.append({"id":qid,"cond":cond,"seed":seed,"gold":gold,"extracted":r["extracted"],"correct":r["correct"],"trajectory":r["trajectory"],"time_s":r["time_s"],"finished":r["finished"]})
            json.dump({"sens_partial":sens},open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
results["sensitivity"]=sens
json.dump(results,open(os.path.join(OUT,"results.json"),"w"),ensure_ascii=False,indent=1)
print("A",sum(r["correct"] for r in rowsA),"/",len(rowsA))
print("B",sum(r["correct"] for r in rowsB),"/",len(rowsB))
print("C",sum(r["correct"] for r in rowsC),"/",len(rowsC))
print("sens A",sum(r["correct"] for r in sens if r["cond"]=="A"),"B",sum(r["correct"] for r in sens if r["cond"]=="B"))
print("DONE")
