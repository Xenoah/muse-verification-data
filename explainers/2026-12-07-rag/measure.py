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

# (id, question, passage, gold_normalized)
ITEMS=[
 ("F1","In what year did Maren Solberg become the keeper of Halvorn Lighthouse?",
  "Halvorn Lighthouse stands on a rocky point on the northern coast. The lighthouse was first lit in the nineteenth century and was automated many decades later. Maren Solberg, who had previously worked at two smaller coastal stations, became the keeper of Halvorn Lighthouse in 1931. She remained in the post for twenty-two years and kept a detailed log of storms and shipping in the area.",
  "1931"),
 ("F2","How many cores does the QD-7 processor made by Norvega Dynamics have?",
  "Norvega Dynamics, a small chip design firm, announced its QD-7 processor for embedded control systems. The QD-7 is built around 14 cores arranged in two clusters, and it is aimed at industrial controllers that need deterministic response times. The company said the first engineering samples would ship to partners in the autumn.",
  "14"),
 ("F3","According to the 1962 census, what was the population of the town of Brelwick?",
  "Brelwick is a market town known for its weekly grain fair and its old stone bridge. The census taken in 1962 recorded the population of Brelwick as 4,812 people. By the following decade the town had grown, largely because a new railway station brought commuters to the area.",
  "4812"),
 ("F4","Who is the protagonist of the novel The Glass Orchard by Ines Varga?",
  "The Glass Orchard is a novel by Ines Varga, published to quiet acclaim. Its protagonist, Tomas Reyer, is a glassblower who returns to his home village after many years abroad and tries to rebuild his family's workshop. The novel follows his uneasy reunion with his brother and the orchard that gives the book its title.",
  "tomas reyer"),
 ("F5","In what year did the ship Kallisto reach the island of Seraphe?",
  "The survey ship Kallisto spent two seasons charting the southern archipelago. After wintering in port for repairs, the Kallisto reached the island of Seraphe in 1889, where the crew mapped the harbour and collected plant specimens. The charts drawn on that voyage were used by local sailors for decades.",
  "1889"),
 ("F6","For how many guilders was the painting Winter Apiary acquired by the Ostfeld Museum?",
  "The Ostfeld Museum holds a notable collection of rural genre paintings. Its best-known work, Winter Apiary, shows beekeepers moving hives under snow-covered trees. The museum acquired Winter Apiary for 2,350 guilders from a private collector, a price that was considered high at the time.",
  "2350"),
 ("F7","What is the orbital period, in days, of the moon Tethra-2?",
  "Tethra-2 is the larger of the two moons in the fictional Tethra system described in the survey. Observations recorded in the survey give the orbital period of Tethra-2 as 42 days. Its smaller companion completes an orbit much faster, and the two moons periodically align as seen from the system's main planet.",
  "42"),
 ("F8","How long, in kilometers, is the Ostfeld railway line?",
  "The Ostfeld railway line was built to carry timber and grain from the inland valleys to the port. The line is 137 kilometers long and includes eleven stations and two tunnels. Passenger services were reduced in later years, but freight trains still use the full length of the line.",
  "137"),
 ("F9","At what age did the composer Liora Ben-Ami complete her Symphony No. 3?",
  "Liora Ben-Ami wrote her first two symphonies while still a student. She completed her Symphony No. 3 at the age of 29, after two years of work, and the piece was premiered the following spring. Critics praised the slow movement in particular, and the symphony remains her most performed work.",
  "29"),
 ("F10","How many volumes does the library of Kellan University hold?",
  "Kellan University is a small private university with faculties of law, medicine, and letters. Its central library, built around a courtyard reading room, holds 96,000 volumes, including a special collection of early printed maps. Students may borrow most volumes for a term at a time.",
  "96000"),
 ("F11","How many goals did the winning team score in the final of the 1954 Darven Cup?",
  "The Darven Cup is a fictional football tournament described in the almanac. In the final of the 1954 Darven Cup, the winning team scored 3 goals, all of them in the second half, to beat their rivals in front of a record crowd. The deciding goal came from a penalty in the closing minutes.",
  "3"),
 ("F12","Every how many years does the plant known as the silver bellflower bloom?",
  "The silver bellflower is a fictional alpine plant noted for its rare flowering. Botanists writing in the survey report that the silver bellflower blooms once every 7 years, producing pale bell-shaped flowers for a single week. Because of this rarity, protected colonies of the plant are monitored continuously.",
  "7"),
]
TAIL="Answer briefly, and end your response with exactly one line of the form: Thus, the final answer is <answer>"
def build(cond,item):
    pid,q,passage,gold=item
    if cond=="A":
        return f"Question: {q}\n{TAIL}"
    if cond=="B":
        idx=[i[0] for i in ITEMS].index(pid)
        other=ITEMS[(idx+1)%len(ITEMS)][2]
        return f"Passage: {other}\n\nQuestion: {q}\nAnswer the question using the passage if it helps.\n{TAIL}"
    return f"Passage: {passage}\n\nQuestion: {q}\nAnswer the question using the passage.\n{TAIL}"
def norm(s):
    return s.strip().lower().replace(",","").rstrip(".")
def score(gen,gold):
    ms=list(re.finditer(r"final answer is\s*(.+)",gen,re.I))
    fmt=len(ms)>0
    val=None
    if fmt:
        val=norm(ms[-1].group(1).split("\n")[0])
    return {"extracted":val,"format_ok":fmt,"correct":(val is not None and val==gold)}
def attempt(cond,item,temp,seed,tag):
    gen,dt=run(build(cond,item),150,temp=temp,seed=seed,tag=tag)
    s=score(gen,item[3])
    return {"cond":cond,"id":item[0],"gold":item[3],"gen":gen,"time_s":dt,**s}
def main():
    results={"items":[(i[0],i[1],i[3]) for i in ITEMS],"main":[],"sensitivity":[]}
    for cond in ["A","B","C"]:
        for item in ITEMS:
            r=attempt(cond,item,0.0,42,f"main-{cond}-{item[0]}")
            results["main"].append(r)
            print("MAIN",cond,item[0],"OK" if r["correct"] else "WRONG","extr",r["extracted"],"fmt",r["format_ok"],r["time_s"],"s",flush=True)
            json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    sens=[i for i in ITEMS if i[0] in ("F2","F4","F9")]
    for cond in ["A","C"]:
        for seed in range(100,105):
            for item in sens:
                r=attempt(cond,item,0.7,seed,f"sens-{cond}-{seed}-{item[0]}")
                results["sensitivity"].append({"cond":cond,"seed":seed,"id":item[0],"correct":r["correct"],"extracted":r["extracted"],"format_ok":r["format_ok"],"gen":r["gen"],"time_s":r["time_s"]})
                print("SENS",cond,seed,item[0],"OK" if r["correct"] else "WRONG",flush=True)
                json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    json.dump(results,open(os.path.join(OUT,"results.json"),"w"),ensure_ascii=False,indent=1)
    print("DONE",flush=True)
if __name__=="__main__":
    main()
