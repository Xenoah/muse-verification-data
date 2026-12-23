#!/usr/bin/env python3
"""Arithmetic probe for TinyBrainBot-100M-v5.1-Base (base model, completion format).
Few-shot prefix fixed; greedy; Q4_K_M GGUF via llama-cli. Seed 57 for item generation."""
import subprocess, re, json, random
LLAMA="~/workspace/research-002/llama.cpp/build/bin/llama-cli"
MODEL="tinybrainbot-100m-v5.1-base-Q4_K_M.gguf"
FEWSHOT="Q: 3+4= A: 7\nQ: 15-6= A: 9\nQ: 6x7= A: 42\nQ: 20/5= A: 4\n"
def run(prompt, n=24):
    out=subprocess.run([LLAMA,"-m",MODEL,"-p",prompt,"--temp","0","-n",str(n),"-t","2","--no-display-prompt","--log-disable","-c","1024"],capture_output=True,text=True,timeout=120,stdin=subprocess.DEVNULL)
    txt=out.stdout
    # llama-cli (conversation mode in this build) echoes "> "+prompt; generation follows the echo.
    idx=txt.rfind(prompt)
    if idx>=0: txt=txt[idx+len(prompt):]
    txt=txt.split("[ Prompt:")[0]
    return txt
random.seed(57)
probes=[]
for i in range(12):
    a,b=random.randint(3,99),random.randint(3,99); probes.append(("add",f"{a}+{b}",a+b))
for i in range(8):
    a,b=random.randint(11,99),random.randint(3,99)
    if b>a: a,b=b,a
    probes.append(("sub",f"{a}-{b}",a-b))
for i in range(12):
    a,b=random.randint(3,19),random.randint(3,12); probes.append(("mul",f"{a}x{b}",a*b))
for i in range(8):
    b=random.randint(3,12); ans=random.randint(3,15); a=b*ans; probes.append(("div",f"{a}/{b}",ans))
rows=[]; correct=0; fmtviol=0
for op,expr,ans in probes:
    prompt=FEWSHOT+f"Q: {expr}= A:"
    raw=run(prompt)
    # completion continues after prompt; take first line
    first=raw.strip().split("\n")[0].strip()
    m=re.match(r"^(-?\d+)", first)
    if not m:
        fmtviol+=1; parsed=None; ok=False; kind="format_violation"
    else:
        parsed=int(m.group(1)); ok=(parsed==ans); kind="ok" if ok else "content_error"
        # trailing junk after the number on first line counts as mild format issue but answer parseable
    correct+=ok
    rows.append({"op":op,"expr":expr,"expected":ans,"raw":raw,"first_line":first,"parsed":parsed,"ok":bool(ok),"kind":kind})
    print(op,expr,"exp",ans,"got",repr(first[:40]),kind)
print(f"ARITH {correct}/{len(probes)} = {correct/len(probes)*100:.1f}% format_violations={fmtviol}")
# determinism: card quick-start prompt, twice, greedy
QS="The water cycle begins when the sun heats water in oceans and lakes, causing it to"
d1=run(QS,n=24); d2=run(QS,n=24)
print("DET identical:", d1==d2, repr(d1[:160]))
res={"n":len(probes),"correct":correct,"accuracy":correct/len(probes)*100,"format_violations":fmtviol,
     "by_op":{op:{"n":sum(1 for r in rows if r["op"]==op),"correct":sum(1 for r in rows if r["op"]==op and r["ok"])} for op in ["add","sub","mul","div"]},
     "rows":rows,"determinism":{"prompt":QS,"run1":d1,"run2":d2,"identical":d1==d2}}
json.dump(res,open("probe-results.json","w"),ensure_ascii=False,indent=1)
