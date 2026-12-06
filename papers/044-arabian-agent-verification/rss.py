import subprocess, json, os, resource
LL=os.path.expanduser("~/workspace/goals/goal/hidden_files/audit-034/llama-b12818/llama-completion")
res={}
for ctx in (2048, 8192, 40960):
    before=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    p=subprocess.run([LL,"-m","Qwen3-0.6B-v4-Q4_K_M.gguf","-p","Hello","-n","16","--temp","0","-t","2","-c",str(ctx),"--no-display-prompt"],
                     capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
    after=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    res[f"c{ctx}"]={"peak_rss_bytes_child_max":after*1024}
    print(ctx, after*1024)
json.dump(res, open("rss.json","w"), indent=2)
