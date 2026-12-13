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
    r=subprocess.run([BIN,"-m",MODEL,"-p",full,"-n",str(n_tokens),"--temp",str(temp),"--seed",str(seed),"-t","4","--no-display-prompt"],capture_output=True,text=True,errors="replace",timeout=1200,stdin=subprocess.DEVNULL)
    gen=extract(r.stdout, full)
    dt=round(time.time()-t0,1)
    RAW.append({"tag":tag,"prompt":user_prompt,"temp":temp,"seed":seed,"gen":gen,"time_s":dt})
    json.dump(RAW,open(os.path.join(OUT,"raw_outputs.json"),"w"),ensure_ascii=False,indent=1)
    return gen, dt

# (id, multi-hop question, accepted answers, [(subquestion, accepted answers), ...])
QUESTIONS=[
 ("Q1","Who wrote the novel that first introduced the character Sherlock Holmes?",
  ["arthur conan doyle","conan doyle"],
  [("Which novel first introduced the character Sherlock Holmes?",["a study in scarlet"]),
   ("Who wrote the novel A Study in Scarlet?",["arthur conan doyle","conan doyle"])]),
 ("Q2","What is the capital of the country where Leonardo da Vinci was born?",
  ["rome"],
  [("In which country was Leonardo da Vinci born?",["italy"]),
   ("What is the capital of Italy?",["rome"])]),
 ("Q3","In what year did the first human land on the natural satellite that orbits the Earth?",
  ["1969"],
  [("What natural satellite orbits the Earth?",["moon","the moon"]),
   ("In what year did the first human land on the Moon?",["1969"])]),
 ("Q4","What language is primarily spoken in the country that contains the largest portion of the Amazon rainforest?",
  ["portuguese"],
  [("Which country contains the largest portion of the Amazon rainforest?",["brazil"]),
   ("What language is primarily spoken in Brazil?",["portuguese"])]),
 ("Q5","What is the nationality of the artist who painted the Mona Lisa?",
  ["italian"],
  [("Who painted the Mona Lisa?",["leonardo da vinci","da vinci"]),
   ("What was Leonardo da Vinci's nationality?",["italian"])]),
 ("Q6","What is the currency of the country where sushi originated?",
  ["yen"],
  [("In which country did sushi originate?",["japan"]),
   ("What is the currency of Japan?",["yen"])]),
]
DIRECT="Answer the following question with a short answer only, no explanation.\n\nQuestion: {q}\nShort answer:"
COT="Answer the following question. Think step by step, then finish with the line 'So the final answer is: <answer>'.\n\nQuestion: {q}"
SELFASK="""Answer the following question using exactly this format. First state whether follow-up questions are needed, then ask each follow-up question you need, answer each one right after it, and only then give the final answer.

Question: Who was the US president during the year in which the Berlin Wall fell?
Are follow up questions needed here: Yes.
Follow up: In which year did the Berlin Wall fall?
Intermediate answer: 1989
Follow up: Who was the US president in 1989?
Intermediate answer: George H. W. Bush
So the final answer is: George H. W. Bush

Question: {q}
Are follow up questions needed here:"""
SUB="Answer the following question with a short answer only, no explanation.\n\nQuestion: {q}\nShort answer:"

def norm(s): return re.sub(r"\s+"," ",s.lower()).strip()
def final_segment(gen):
    m=list(re.finditer(r"final answer is:?\s*(.+)", gen, flags=re.I))
    if m: return m[-1].group(1).strip()
    return gen
def score(gen, accepted):
    seg=norm(final_segment(gen))
    hit=any(a in seg for a in accepted)
    whole=any(a in norm(gen) for a in accepted)
    has_marker=bool(re.search(r"final answer is", gen, flags=re.I))
    return {"hit_final":hit,"hit_anywhere":whole,"has_marker":has_marker}

def main():
    results={"questions":[]}
    # subquestions first (temp 0.0, 3 runs each)
    for qid,q,acc,subs in QUESTIONS:
        entry={"id":qid,"question":q,"subs":[],"main":{}}
        for sq,sacc in subs:
            runs=[]
            for r in range(3):
                gen,dt=run(SUB.format(q=sq),48,temp=0.0,seed=42,tag=f"{qid}-sub")
                s=score(gen,sacc)
                runs.append({"gen":gen,"time_s":dt,**s})
            entry["subs"].append({"subquestion":sq,"runs":runs,"correct_runs":sum(x["hit_final"] or x["hit_anywhere"] for x in runs)})
        results["questions"].append(entry)
        json.dump(results,open(os.path.join(OUT,"results.json"),"w"),ensure_ascii=False,indent=1)
    # main conditions (temp 0.7, 5 samples)
    for idx,(qid,q,acc,subs) in enumerate(QUESTIONS):
        entry=results["questions"][idx]
        for cond,tmpl,ntok in [("direct",DIRECT,48),("cot",COT,192),("selfask",SELFASK,224)]:
            runs=[]
            for s in range(5):
                gen,dt=run(tmpl.format(q=q),ntok,temp=0.7,seed=100+s,tag=f"{qid}-{cond}")
                sc=score(gen,acc)
                runs.append({"gen":gen,"time_s":dt,**sc})
            entry["main"][cond]={"runs":runs,"correct":sum(x["hit_final"] for x in runs),"correct_anywhere":sum(x["hit_anywhere"] for x in runs)}
        json.dump(results,open(os.path.join(OUT,"results.json"),"w"),ensure_ascii=False,indent=1)
    print(json.dumps({e["id"]:{c:e["main"][c]["correct"] for c in e["main"]} for e in results["questions"]},indent=1))
if __name__=="__main__":
    main()
