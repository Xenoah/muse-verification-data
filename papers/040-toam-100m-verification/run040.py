import subprocess, json, time, sys, os, re
BIN=os.path.expanduser("~/workspace/goals/goal/hidden_files/audit-034/llama-b12818")
env=dict(os.environ, LD_LIBRARY_PATH=BIN+":"+os.environ.get("LD_LIBRARY_PATH",""))
probes=json.load(open("probes.json"))
def run(model, threads):
    results=[]
    for p in probes:
        t0=time.perf_counter()
        r=subprocess.run([f"{BIN}/llama-cli","-m",model,"-p",p["prompt"],"--temp","0","-n","256","-t",str(threads),"-c","2048","--no-display-prompt","--no-conversation"],capture_output=True,text=True,env=env,timeout=300)
        dt=(time.perf_counter()-t0)*1000
        out=r.stdout
        # strip llama-cli trailing markers
        gen=out.split("[ Prompt:")[0].strip()
        results.append({"id":p["id"],"ms":round(dt,1),"raw":gen})
        print(p["id"], round(dt), gen[:90].replace("\n"," "), flush=True)
    return results
model=sys.argv[1]; threads=sys.argv[2]; outfile=sys.argv[3]
res=run(model, int(threads))
json.dump(res, open(outfile,"w"), indent=2, ensure_ascii=False)
