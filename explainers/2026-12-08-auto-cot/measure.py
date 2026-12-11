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
    full=f"<|im_start|>system\nYou are a helpful assistant. When you solve a math problem, end your response with exactly one line of the form: The answer is <number><|im_end|>\n<|im_start|>user\n{user_prompt}<|im_end|>\n<|im_start|>assistant\n"
    t0=time.time()
    r=subprocess.run([BIN,"-m",MODEL,"-p",full,"-n",str(n_tokens),"--temp",str(temp),"--seed",str(seed),"-t","4","--no-display-prompt"],capture_output=True,text=True,errors="replace",timeout=900,stdin=subprocess.DEVNULL)
    gen=extract(r.stdout, full)
    dt=round(time.time()-t0,1)
    RAW.append({"tag":tag,"prompt":user_prompt,"temp":temp,"seed":seed,"gen":gen,"time_s":dt})
    json.dump(RAW,open(os.path.join(OUT,"raw_outputs.json"),"w"),ensure_ascii=False,indent=1)
    return gen, dt

# Demo pool: diverse types (id, question, gold)
POOL=[
 ("D1","Sara picked 23 apples in the morning and 18 apples in the afternoon. How many apples did she pick in all?","41"),
 ("D2","A baker needs to bake 12 muffins. He has already baked 5 muffins. If each muffin takes 4 minutes to bake, how long will it take him to bake the rest?","28"),
 ("D3","There are 6 boxes. Each box holds 7 pencils. How many pencils are there in total?","42"),
 ("D4","Nina uploaded 60 photos. She put 25 photos into one album and divided the rest equally into 5 albums. How many photos are in each of the 5 albums?","7"),
 ("D5","Tom had 50 dollars. He bought 3 notebooks at 6 dollars each. How much money does he have left?","32"),
 ("D6","A library has 148 fiction books and 96 non-fiction books. How many more fiction books than non-fiction books are there?","52"),
 ("D7","A train travels 180 kilometers in 3 hours at a constant speed. How many kilometers does it travel in one hour?","60"),
 ("D8","Jake read 15 pages on Monday and twice as many pages on Tuesday. How many pages did he read on Tuesday?","30"),
]
# Similar-only pool: all "rest" type
SIMPOOL=[
 ("S1","A cook needs to boil 10 eggs. He has already boiled 4 eggs. If each egg takes 2 minutes to boil, how long will it take him to boil the rest?","12"),
 ("S2","A worker needs to pack 18 boxes. He has already packed 9 boxes. If each box takes 3 minutes to pack, how long will it take him to pack the rest?","27"),
 ("S3","A chef needs to cook 12 potatoes. He has already cooked 5 potatoes. If each potato takes 4 minutes to cook, how long will it take him to cook the rest?","28"),
 ("S4","A tailor needs to sew 20 buttons. He has already sewn 12 buttons. If each button takes 2 minutes to sew, how long will it take him to sew the rest?","16"),
]
TEST=[
 ("T1","A chef needs to cook 9 potatoes. He has already cooked 7 potatoes. If each potato takes 3 minutes to cook, how long will it take him to cook the rest?","6"),
 ("T2","A painter needs to paint 14 chairs. He has already painted 6 chairs. If each chair takes 5 minutes to paint, how long will it take him to paint the rest?","40"),
 ("T3","Wendy uploaded 79 pictures. She put 44 pictures into one album and put the rest equally into 5 different albums. How many pictures were in each of the 5 albums?","7"),
 ("T4","A teacher has 96 stickers. She keeps 16 stickers and divides the rest equally among 8 students. How many stickers does each student get?","10"),
 ("T5","Lisa had 80 dollars. She bought 4 toys at 9 dollars each and a book for 12 dollars. How much money does she have left?","32"),
 ("T6","A farm collected 5 baskets with 12 eggs in each basket. They sold 23 eggs. How many eggs are left?","37"),
 ("T7","There are 7 shelves with 8 books on each shelf, plus 5 books on a table. How many books are there in total?","61"),
 ("T8","Sam scored 15 points in the first game and 3 times as many points in the second game. How many points did he score in the two games in total?","60"),
 ("T9","A garden has 13 rows with 6 plants in each row. Then 19 plants died. How many plants remain?","59"),
 ("T10","Emma bought 3 packs of 24 cards each. She gave 18 cards to her friend. How many cards does she have left?","54"),
 ("T11","A chef needs to cook 15 potatoes. He has already cooked 8 potatoes. If each potato takes 9 minutes to cook, how long will it take him to cook the rest?","63"),
 ("T12","There were 45 birds in a tree. Then 18 birds flew away, and later 7 more birds arrived. How many birds are in the tree now?","34"),
]
def get_answer(gen):
    ms=list(re.finditer(r"[Tt]he answer is[:\s]*\$?\s*(-?[\d,]+(?:\.\d+)?)",gen))
    if ms: return ms[-1].group(1).replace(",","")
    # fallback: last number in the generation (conclusion sentences carry it)
    nums=re.findall(r"-?\d[\d,]*(?:\.\d+)?",gen)
    return nums[-1].replace(",","") if nums else None
def steps_of(gen):
    # count explicit step markers first (Step N / N. items); fallback to non-empty lines
    marks=re.findall(r"(?im)^\s*(?:step\s+\d+|\d+\s*[.\)])\s",gen)
    if marks: return len(marks)
    lines=[l for l in gen.split("\n") if l.strip() and "answer is" not in l.lower()]
    return len(lines)
def gen_demo(item):
    pid,q,gold=item
    prompt=f"Q: {q}\nA: Let's think step by step."
    gen,dt=run(prompt,200,0.0,42,tag=f"demo-{pid}")
    ans=get_answer(gen)
    steps=steps_of(gen)
    ok=(ans is not None and ans.rstrip("0").rstrip(".")==gold) if ans else False
    # numeric equality
    try: ok = ans is not None and float(ans)==float(gold)
    except: ok=False
    heur = steps<=5  # question token limit: all pool questions < 60 tokens by construction
    return {"id":pid,"q":q,"gold":gold,"gen":gen,"extracted":ans,"correct":ok,"steps":steps,"heuristic_pass":heur,"time_s":dt}

results={}
# Stage 1
demos=[gen_demo(it) for it in POOL]
simdemos=[gen_demo(it) for it in SIMPOOL]
json.dump({"demos":demos,"simdemos":simdemos},open(os.path.join(OUT,"stage1.json"),"w"),ensure_ascii=False,indent=1)
def demo_block(ds):
    parts=[]
    for d in ds:
        if not d["heuristic_pass"]: continue
        parts.append(f"Q: {d['q']}\nA: {d['gen']}")
    return "\n\n".join(parts)
blockB=demo_block(demos)
blockC=demo_block(simdemos)
def build(cond,q):
    if cond=="A": return f"Q: {q}\nA: Let's think step by step."
    if cond=="B": return blockB+f"\n\nQ: {q}\nA: Let's think step by step."
    return blockC+f"\n\nQ: {q}\nA: Let's think step by step."
def score(gen,gold):
    a=get_answer(gen)
    if a is None: return None,False
    try: return a, float(a)==float(gold)
    except: return a,False
main={}
for cond in ["A","B","C"]:
    rows=[]
    for tid,q,gold in TEST:
        gen,dt=run(build(cond,q),250,0.0,42,tag=f"main-{cond}-{tid}")
        a,ok=score(gen,gold)
        rows.append({"id":tid,"gold":gold,"extracted":a,"correct":ok,"gen":gen,"time_s":dt})
        json.dump({"demos":demos,"simdemos":simdemos,"main_partial":rows,"cond":cond},open(os.path.join(OUT,"results_incremental.json"),"w"),ensure_ascii=False,indent=1)
    main[cond]=rows
sens={}
for tid in ["T1","T3","T5"]:
    q,gold=[(x[1],x[2]) for x in TEST if x[0]==tid][0]
    for cond in ["A","B"]:
        rows=[]
        for seed in range(100,105):
            gen,dt=run(build(cond,q),250,0.7,seed,tag=f"sens-{cond}-{tid}-{seed}")
            a,ok=score(gen,gold)
            rows.append({"seed":seed,"extracted":a,"correct":ok,"gen":gen,"time_s":dt})
        sens[f"{cond}-{tid}"]=rows
json.dump({"demos":demos,"simdemos":simdemos,"main":main,"sensitivity":sens},open(os.path.join(OUT,"results.json"),"w"),ensure_ascii=False,indent=1)
print("DONE")
for c in ["A","B","C"]:
    print(c, sum(r["correct"] for r in main[c]), "/12")
print("demos correct:", sum(d["correct"] for d in demos), "/8 pass-heur:", sum(d["heuristic_pass"] for d in demos))
print("simdemos correct:", sum(d["correct"] for d in simdemos), "/4 pass-heur:", sum(d["heuristic_pass"] for d in simdemos))
