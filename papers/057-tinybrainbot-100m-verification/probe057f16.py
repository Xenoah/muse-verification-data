import subprocess, re, json, random
LLAMA="~/workspace/research-002/llama.cpp/build/bin/llama-cli"
FEWSHOT="Q: 3+4= A: 7\nQ: 15-6= A: 9\nQ: 6x7= A: 42\nQ: 20/5= A: 4\n"
def run(model,prompt,n=24):
    out=subprocess.run([LLAMA,"-m",model,"-p",prompt,"--temp","0","-n",str(n),"-t","2","--no-display-prompt","--log-disable","-c","1024"],capture_output=True,text=True,timeout=180,stdin=subprocess.DEVNULL)
    txt=out.stdout; idx=txt.rfind(prompt)
    if idx>=0: txt=txt[idx+len(prompt):]
    return txt.split("[ Prompt:")[0]
random.seed(57)
probes=[]
for i in range(12):
    a,b=random.randint(3,99),random.randint(3,99); probes.append((f"{a}+{b}",a+b))
for i in range(8):
    a,b=random.randint(11,99),random.randint(3,99)
    if b>a: a,b=b,a
    probes.append((f"{a}-{b}",a-b))
rows=[]
for expr,ans in probes[:10]:
    raw=run("tinybrainbot-100m-v5.1-base-F16.gguf", FEWSHOT+f"Q: {expr}= A:")
    first=raw.strip().split("\n")[0].strip()
    m=re.match(r"^(-?\d+)", first)
    rows.append({"expr":expr,"expected":ans,"first_line":first,"parsed":int(m.group(1)) if m else None,"ok":bool(m and int(m.group(1))==ans)})
    print(expr,ans,repr(first[:60]),rows[-1]["ok"])
print("F16 subset:", sum(r["ok"] for r in rows),"/10")
json.dump({"model":"F16","format":"few-shot terse","n":10,"correct":sum(r["ok"] for r in rows),"rows":rows}, open("probe-results-f16-subset.json","w"), ensure_ascii=False, indent=1)
