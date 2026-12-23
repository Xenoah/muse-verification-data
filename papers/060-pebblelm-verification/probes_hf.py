import json, re, time, resource, sys
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_num_threads(4)
tok = AutoTokenizer.from_pretrained("basemodel")
model = AutoModelForCausalLM.from_pretrained("basemodel", dtype=torch.float32)
model.eval()
n_params = sum(p.numel() for p in model.parameters())
print("transformers n_params:", n_params)
SYS = "You are Pebble, a helpful AI assistant. You always answer in English, clearly and accurately."
def chat(user, n=160):
    msgs=[{"role":"system","content":SYS},{"role":"user","content":user}]
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ids = tok(text, return_tensors="pt")
    t0=time.time()
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=n, do_sample=False,
                             eos_token_id=[0,2], pad_token_id=0)
    dt=time.time()-t0
    gen = out[0][ids["input_ids"].shape[1]:]
    return tok.decode(gen, skip_special_tokens=True), len(gen), dt
probes=[
 ("identity","Who are you? What model are you?"),
 ("hey","Hey!"),
 ("widget_arith","What is 84 * 3 / 2?"),
 ("widget_universe","Tell me an interesting fact about the universe!"),
 ("widget_quantum","Explain quantum computing in simple terms."),
 ("japanese","こんにちは。自己紹介してください。"),
 ("wordproblem","Maria buys 3 packs of pencils with 12 pencils in each pack. She gives 5 pencils to her friend. How many pencils does she have left?"),
]
res={}
for name,q in probes:
    a,nt,dt = chat(q)
    res[name]={"q":q,"a":a,"gen_tokens":nt,"seconds":round(dt,2)}
    open(f"hf-probe-{name}.txt","w").write(a)
    print("==",name,f"({nt} tok, {dt:.1f}s) =="); print(a[:600]); print()
arith=[("7 + 5",12),("13 - 8",5),("6 * 7",42),("81 / 9",9),("24 + 39",63),("100 - 37",63),
("9 * 8",72),("56 / 7",8),("15 + 27",42),("90 - 44",46),("12 * 4",48),("144 / 12",12),
("38 + 17",55),("73 - 29",44),("11 * 11",121),("96 / 8",12),("250 + 175",425),("500 - 123",377),
("17 * 3",51),("84 * 3 / 2",126)]
ares=[]
for expr, ans in arith:
    a,nt,dt = chat(f"What is {expr}? Answer with the final answer in the form 'Final answer: N'.", n=120)
    m=re.findall(r"Final answer:\s*(-?[\d,]+)", a)
    got=int(m[-1].replace(",","")) if m else None
    ares.append({"expr":expr,"expected":ans,"got":got,"ok":got==ans,"raw":a})
    print(expr,"expected",ans,"got",got,"OK" if got==ans else "NG")
print("arith score:", sum(r["ok"] for r in ares),"/",len(ares))
res["__meta__"]={"n_params":n_params,"peak_rss_kb":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
json.dump(res, open("hf-probes.json","w"), indent=1, ensure_ascii=False)
json.dump(ares, open("hf-arith-probe.json","w"), indent=1, ensure_ascii=False)
