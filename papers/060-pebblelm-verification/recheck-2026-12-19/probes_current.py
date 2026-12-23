import subprocess,json,re,os
BIN="~/workspace/goals/goal/hidden_files/audit-046/llama-b12934/llama-completion"
SYS="You are Pebble, a helpful AI assistant. You always answer in English, clearly and accurately."
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def run(model,user,n=160):
    p=f"<|im_start|>system\n{SYS}<|im_end|>\n<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n"
    cmd=[BIN,"-m",model,"-p",p,"-n",str(n),"--temp","0","--seed","42","-t","4","--no-display-prompt","-no-cnv"]
    r=subprocess.run(cmd,capture_output=True,text=True,timeout=300)
    return r.returncode,r.stdout,r.stderr[-2000:]
probes=[("identity","Who are you? What model are you?"),("hey","Hey!"),("hello","Hello?"),("help","Can you help me?"),("widget_arith","What is 84 * 3 / 2?"),("japanese","こんにちは。自己紹介してください。"),("wordproblem","Maria buys 3 packs of pencils with 12 pencils in each pack. She gives 5 pencils to her friend. How many pencils does she have left?")]
out={}
for tag,model in [("q8","pebblelm-v1-80m-q8_0.gguf"),("f16","pebblelm-v1-80m-f16.gguf")]:
    for name,q in probes:
        if tag=="f16" and name not in ("identity","hey","widget_arith"): continue
        rc,a,err=run(model,q)
        out[f"{name}_{tag}"]={"q":q,"rc":rc,"a":a}
        print(tag,name,rc,repr(a[:300]))
arith=[("7 + 5",12),("13 - 8",5),("6 * 7",42),("81 / 9",9),("24 + 39",63),("100 - 37",63),("9 * 8",72),("56 / 7",8),("15 + 27",42),("90 - 44",46),("12 * 4",48),("144 / 12",12),("38 + 17",55),("73 - 29",44),("11 * 11",121),("96 / 8",12),("250 + 175",425),("500 - 123",377),("17 * 3",51),("84 * 3 / 2",126)]
res=[]
for expr,ans in arith:
    rc,a,err=run("pebblelm-v1-80m-q8_0.gguf",f"What is {expr}? Answer with the final answer in the form 'Final answer: N'.",n=120)
    m=re.findall(r"Final answer:\s*(-?[\d,]+)",a); got=int(m[-1].replace(",","")) if m else None
    eq=re.findall(r"=\s*(-?[\d,]+)",a); content=int(eq[-1].replace(",","")) if eq else got
    res.append({"expr":expr,"expected":ans,"format_got":got,"format_ok":got==ans,"format_present":got is not None,"content_got":content,"content_ok":content==ans,"raw":a,"rc":rc})
    print(expr,ans,repr(a[:120]),"content",content)
json.dump(out,open("llama-probes-current.json","w"),indent=1,ensure_ascii=False)
json.dump(res,open("llama-arith-q8-current.json","w"),indent=1,ensure_ascii=False)
print("arith content",sum(r['content_ok'] for r in res),"/20 format_present",sum(r['format_present'] for r in res))
