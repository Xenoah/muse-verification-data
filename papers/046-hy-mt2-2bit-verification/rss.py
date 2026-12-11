import subprocess, resource, sys, json
out={}
for name, model in [("2bit_remap","Hy-MT2-2bit-type40.gguf"),("q8","Hy-MT2-1.8B-Q8_0.gguf")]:
    before = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    p = subprocess.run(["./llama-pr19357/build/bin/llama-cli","-m",model,"-p","Hello","-n","1","-t","1","-c","512","--temp","0","--seed","42"], capture_output=True, text=True, timeout=1200)
    after = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    out[name]={"child_ru_maxrss_kb": after, "rc": p.returncode}
    print(name, after, "KB rc", p.returncode, flush=True)
json.dump(out, open("rss.json","w"), indent=1)
