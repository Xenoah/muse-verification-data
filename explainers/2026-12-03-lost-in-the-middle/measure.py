import subprocess, re, json, time, os, random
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

FIRST=["Mina","Ken","Sara","Tom","Yuki","Leo","Ana","Rui","Nora","Ivy","Omar","Lena","Hugo","Mira","Sana","Theo","Uma","Vera","Walt","Xena","Yara","Zane","Elif","Dario","Femi","Gita","Hana","Ivan","Juno","Kofi"]
LAST=["Aoki","Berg","Chen","Dias","Eto","Falk","Gomes","Haas","Ito","Jang","Kato","Lund","Mori","Nagy","Osei","Park","Quist","Rios","Sato","Tran","Ueda","Voss","Wada","Xu","Yilmaz","Zhang","Abel","Bose","Crane","Dube"]
# Build 12 sets deterministically: each set = 20 (name, code) pairs, target index in list order fixed by construction; position condition moves target record.
SETS=[]
rng=random.Random(20261203)
used_names=set()
for s in range(12):
    pairs=[]
    names=set()
    while len(pairs)<20:
        n=rng.choice(FIRST)+" "+rng.choice(LAST)
        if n in names or n in used_names: continue
        names.add(n)
        code=f"{rng.randint(1000,9999)}"
        if any(c==code for _,c in pairs): continue
        pairs.append((n,code))
    used_names.update(names)
    target=pairs[0]  # canonical target is pairs[0]; we reposition it
    rest=pairs[1:]
    SETS.append({"id":f"S{s+1}","target_name":target[0],"target_code":target[1],"rest":rest,"all":pairs})
def build_prompt(st, pos):
    rest=list(st["rest"])
    idx={1:0,10:9,20:19}[pos]
    lst=rest[:idx]+[(st["target_name"],st["target_code"])]+rest[idx:]
    assert len(lst)==20 and lst[idx][0]==st["target_name"]
    lines=[f"- {n}: {c}" for n,c in lst]
    return ("Here is a list of access codes for 20 people.\n\n"+"\n".join(lines)+
            f"\n\nQuestion: What is the access code for {st['target_name']}? Answer with only the 4-digit code, in the form #### code.")
def score(gen, gold):
    ms=list(re.finditer(r"####\s*([0-9]{4})", gen))
    fmt=len(ms)>0
    val=ms[-1].group(1) if fmt else None
    if not fmt:
        m2=re.search(r"\b([0-9]{4})\b", gen)
        val_loose=m2.group(1) if m2 else None
    else:
        val_loose=val
    return {"extracted":val,"extracted_loose":val_loose,"format_ok":fmt,"correct":(val==gold),"correct_loose":(val_loose==gold)}
def attempt(st, pos, temp, seed, tag):
    gen,dt=run(build_prompt(st,pos), 48, temp=temp, seed=seed, tag=tag)
    s=score(gen, st["target_code"])
    return {"set":st["id"],"pos":pos,"gold":st["target_code"],"gen":gen,"time_s":dt,**s}
def main():
    results={"sets":[{"id":s["id"],"target_name":s["target_name"],"target_code":s["target_code"],"all":s["all"]} for s in SETS],"main":[],"sensitivity":[]}
    for st in SETS:
        for pos in [1,10,20]:
            r=attempt(st,pos,0.0,42,f"{st['id']}-pos{pos}")
            results["main"].append(r)
            print(st["id"],"pos",pos,"OK" if r["correct"] else "WRONG","extr",r["extracted"],"fmt",r["format_ok"],flush=True)
            json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    sens=[s for s in SETS if s["id"] in ("S1","S5","S9")]
    for st in sens:
        for seed in range(100,105):
            for pos in [1,10,20]:
                r=attempt(st,pos,0.7,seed,f"{st['id']}-sens{seed}-pos{pos}")
                results["sensitivity"].append({"set":st["id"],"seed":seed,"pos":pos,"correct":r["correct"],"correct_loose":r["correct_loose"],"extracted":r["extracted"],"format_ok":r["format_ok"],"gen":r["gen"]})
                print(st["id"],"sens",seed,"pos",pos,"OK" if r["correct"] else "WRONG",flush=True)
                json.dump(results,open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    json.dump(results,open(os.path.join(OUT,"results.json"),"w"),ensure_ascii=False,indent=1)
    print("DONE",flush=True)
if __name__=="__main__":
    main()
