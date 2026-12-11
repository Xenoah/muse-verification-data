#!/usr/bin/env python3
"""Run a command, sample child VmHWM from /proc, report peak RSS + rusage."""
import subprocess, sys, time, resource, json, os

cmd = sys.argv[1:]
env = dict(os.environ)
p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
peak = 0
while p.poll() is None:
    try:
        for line in open(f"/proc/{p.pid}/status"):
            if line.startswith("VmHWM:"):
                peak = max(peak, int(line.split()[1]))  # kB
    except FileNotFoundError:
        break
    time.sleep(0.05)
out, err = p.communicate()
ru = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss  # kB on Linux
res = {"cmd": cmd, "rc": p.returncode, "sampled_peak_rss_kb": peak,
       "sampled_peak_rss_mb": round(peak/1024, 1),
       "rusage_children_maxrss_kb": ru, "rusage_maxrss_mb": round(ru/1024, 1)}
sys.stdout.write(out)
sys.stderr.write(err)
print(json.dumps(res, indent=1), file=sys.stderr)
json.dump(res, open("rss-gen-id.json", "w"), indent=1)
