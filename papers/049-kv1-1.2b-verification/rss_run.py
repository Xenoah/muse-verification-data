import subprocess, time, resource, json, os, sys
BIN=os.path.abspath("../audit-046/llama-b12934")
env=dict(os.environ); env["LD_LIBRARY_PATH"]=BIN
cmd=[BIN+"/llama-cli","-m","akal-1b-q4_k_m.gguf","-p","Briefly explain why the sky is blue.","-n","32","-t","4","-c","4096","--temp","0","--seed","42","--single-turn"]
p=subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, stdin=subprocess.DEVNULL, env=env)
peak=0
while p.poll() is None:
    try:
        for line in open(f"/proc/{p.pid}/status"):
            if line.startswith("VmHWM:"): peak=max(peak,int(line.split()[1]))
    except FileNotFoundError: break
    time.sleep(0.05)
out,err=p.communicate()
ru=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
res={"rc":p.returncode,"sampled_peak_rss_kb":peak,"sampled_peak_rss_MB":round(peak/1024,1),"sampled_peak_rss_MiB":round(peak/1024,1),"rusage_children_maxrss_kb":ru,"ctx":2048,"threads":4,"n_gen":64}
json.dump(res, open("rss-cli-c4096.json","w"), indent=1)
open("rss-cli-c4096.out","w").write(out); open("rss-cli-c4096.err","w").write(err)
print(json.dumps(res))
