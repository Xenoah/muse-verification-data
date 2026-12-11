import os, resource, subprocess, sys, json
# usage: rss034.py <outfile.json> -- cmd...
out = sys.argv[1]; cmd = sys.argv[3:]
env = dict(os.environ); env["LD_LIBRARY_PATH"] = os.path.join(os.getcwd(), "llama-b12818")
p = subprocess.run(cmd, capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL, timeout=600)
ru = resource.getrusage(resource.RUSAGE_CHILDREN)
res = {"cmd": cmd, "returncode": p.returncode, "peak_rss_kb_children": ru.ru_maxrss,
       "peak_rss_mb": round(ru.ru_maxrss/1024, 1), "stderr_tail": p.stderr[-1500:], "stdout_tail": p.stdout[-500:]}
json.dump(res, open(out, "w"), indent=1)
print(json.dumps(res, indent=1)[:2000])
