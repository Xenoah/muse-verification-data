#!/usr/bin/env python3
"""Secondary format: same 40 items (seed 57, same generation) in natural Q&A format."""
import subprocess, re, json, random
LLAMA="~/workspace/research-002/llama.cpp/build/bin/llama-cli"
MODEL="tinybrainbot-100m-v5.1-base-Q4_K_M.gguf"
def run(prompt, n=24):
    out=subprocess.run([LLAMA,"-m",MODEL,"-p",prompt,"--temp","0","-n",str(n),"-t","2","--no-display-prompt","--log-disable","-c","1024"],capture_output=True,text=True,timeout=120,stdin=subprocess.DEVNULL)
    txt=out.stdout; idx=txt.rfind(prompt)
    if idx>=0: txt=txt[idx+len(prompt):]
    return txt.split("[ Prompt:")[0]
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
sym={"add":"+","sub":"-","mul":"x","div":"/"}
rows=[]; correct=0; fmtviol=0
for op,expr,ans in probes:
    a,b=expr.split(sym[op])
    prompt=f"Question: What is {a} {sym[op]} {b}?\nAnswer:"
    raw=run(prompt)
    first=raw.strip().split("\n")[0].strip()
    m=re.search(r"-?\d+(?:\.\d+)?", first)
    if not first or (m is None):
        fmtviol+=1; parsed=None; ok=False; kind="format_violation"
    else:
        v=float(m.group()); parsed=int(v) if v==int(v) else v
        ok=(parsed==ans); kind="ok" if ok else "content_error"
    correct+=ok
    rows.append({"op":op,"expr":expr,"expected":ans,"raw":raw,"first_line":first,"parsed":parsed,"ok":bool(ok),"kind":kind})
    print(op,expr,"exp",ans,"got",repr(first[:50]),kind)
print(f"NATURAL {correct}/{len(probes)} = {correct/len(probes)*100:.1f}% format_violations={fmtviol}")
res={"format":"natural Question/Answer","n":len(probes),"correct":correct,"accuracy":correct/len(probes)*100,"format_violations":fmtviol,
 "by_op":{op:{"n":sum(1 for r in rows if r["op"]==op),"correct":sum(1 for r in rows if r["op"]==op and r["ok"])} for op in ["add","sub","mul","div"]},"rows":rows}
json.dump(res,open("probe-results-natural.json","w"),ensure_ascii=False,indent=1)
