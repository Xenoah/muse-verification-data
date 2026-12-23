import subprocess,json,re,os
BIN="~/workspace/goals/goal/hidden_files/audit-046/llama-b12934/llama-completion"
SYS="You are Pebble, a helpful AI assistant. You always answer in English, clearly and accurately."
D=os.path.expanduser("~/workspace/goals/goal/hidden_files/audit-060/recheck-2026-12-19"); os.chdir(D)
M="../models/pebblelm-q8-pre-fixed.gguf"
def run(user,n=160):
 p=f"<|im_start|>system\n{SYS}<|im_end|>\n<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n"
 r=subprocess.run([BIN,"-m",M,"-p",p,"-n",str(n),"--temp","0","--seed","42","-t","4","--no-display-prompt","-no-cnv"],capture_output=True,text=True,timeout=300)
 return r.returncode,r.stdout
probes=[("identity","Who are you? What model are you?"),("hey","Hey!"),("hello","Hello?"),("help","Can you help me?"),("widget_arith","What is 84 * 3 / 2?"),("wordproblem","Maria buys 3 packs of pencils with 12 pencils in each pack. She gives 5 pencils to her friend. How many pencils does she have left?")]
out={}
for name,q in probes:
 rc,a=run(q); out[name]={"q":q,"rc":rc,"a":a}; print(name,rc,repr(a[:250]))
arith=[("7 + 5",12),("13 - 8",5),("6 * 7",42),("81 / 9",9),("24 + 39",63),("100 - 37",63),("9 * 8",72),("56 / 7",8),("15 + 27",42),("90 - 44",46),("12 * 4",48),("144 / 12",12),("38 + 17",55),("73 - 29",44),("11 * 11",121),("96 / 8",12),("250 + 175",425),("500 - 123",377),("17 * 3",51),("84 * 3 / 2",126)]
res=[]
for expr,ans in arith:
 rc,a=run(f"What is {expr}? Answer with the final answer in the form 'Final answer: N'.",120)
 eq=re.findall(r"=\s*(-?[\d,]+)",a); c=int(eq[-1].replace(",","")) if eq else None
 res.append({"expr":expr,"expected":ans,"content_got":c,"content_ok":c==ans,"format_present":"Final answer:" in a,"raw":a})
 print(expr,repr(a[:100]))
json.dump(out,open("llama-probes-old-fixed-q8.json","w"),indent=1,ensure_ascii=False)
json.dump(res,open("llama-arith-old-fixed-q8.json","w"),indent=1,ensure_ascii=False)
print("old arith",sum(r['content_ok'] for r in res),"/20")
