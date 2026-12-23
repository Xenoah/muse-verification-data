import subprocess, json, os, re, sys
BIN="~/workspace/goals/goal/hidden_files/audit-046/llama-b12934/llama-completion"
SYS="You are Pebble, a helpful AI assistant. You always answer in English, clearly and accurately."
def run(model, user, n=160, temp=0.0, seed=42):
    prompt=f"<|im_start|>system\n{SYS}<|im_end|>\n<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n"
    cmd=[BIN,"-m",model,"-p",prompt,"-n",str(n),"--temp",str(temp),"--seed",str(seed),"-t","4","--no-display-prompt"]
    r=subprocess.run(cmd,capture_output=True,text=True,timeout=600)
    return r.stdout
M_Q8="models/pebblelm-v1-80m-q8_0.gguf"
M_F16="models/pebblelm-v1-80m-f16.gguf"
os.chdir("~/workspace/goals/goal/hidden_files/audit-060")
out={}
probes=[
 ("identity_q8", M_Q8, "Who are you? What model are you?"),
 ("hey_q8", M_Q8, "Hey!"),
 ("widget_arith_q8", M_Q8, "What is 84 * 3 / 2?"),
 ("widget_universe_q8", M_Q8, "Tell me an interesting fact about the universe!"),
 ("widget_quantum_q8", M_Q8, "Explain quantum computing in simple terms."),
 ("japanese_q8", M_Q8, "こんにちは。自己紹介してください。"),
 ("wordproblem_q8", M_Q8, "Maria buys 3 packs of pencils with 12 pencils in each pack. She gives 5 pencils to her friend. How many pencils does she have left?"),
 ("identity_f16", M_F16, "Who are you? What model are you?"),
 ("widget_arith_f16", M_F16, "What is 84 * 3 / 2?"),
]
for name, model, q in probes:
    txt=run(model,q)
    out[name]={"model":model,"q":q,"a":txt}
    open(f"probe-{name}.txt","w").write(txt)
    print("==",name,"=="); print(txt[:500]); print()
# arithmetic set, greedy, Q8
arith=[("7 + 5",12),("13 - 8",5),("6 * 7",42),("81 / 9",9),("24 + 39",63),("100 - 37",63),
("9 * 8",72),("56 / 7",8),("15 + 27",42),("90 - 44",46),("12 * 4",48),("144 / 12",12),
("38 + 17",55),("73 - 29",44),("11 * 11",121),("96 / 8",12),("250 + 175",425),("500 - 123",377),
("17 * 3",51),("84 * 3 / 2",126)]
res=[]
for expr, ans in arith:
    txt=run(M_Q8, f"What is {expr}? Answer with the final answer in the form 'Final answer: N'.", n=120)
    m=re.findall(r"Final answer:\s*(-?[\d,]+)", txt)
    got=int(m[-1].replace(",","")) if m else None
    res.append({"expr":expr,"expected":ans,"got":got,"ok":got==ans,"raw":txt})
    print(expr,"expected",ans,"got",got, "OK" if got==ans else "NG")
json.dump(res, open("arith-probe.json","w"), indent=1, ensure_ascii=False)
print("arith score:", sum(r["ok"] for r in res), "/", len(res))
json.dump(out, open("probes.json","w"), indent=1, ensure_ascii=False)
