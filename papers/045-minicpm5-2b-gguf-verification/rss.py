#!/usr/bin/env python3
"""Peak RSS of llama-server idle-loaded at a given context size (own measurement)."""
import subprocess, time, os, sys, json

BIN = os.path.expanduser("~/workspace/goals/goal/hidden_files/audit-034/llama-b12818/llama-server")
MODEL = os.path.expanduser("~/workspace/goals/goal/hidden_files/audit-045/MiniCPM5-2B-Q4_K_M.gguf")

def peak_rss_kb(pid):
    peak = 0
    # sum VmHWM of process (single process server)
    try:
        with open(f"/proc/{pid}/status") as f:
            for line in f:
                if line.startswith("VmHWM:"):
                    peak = int(line.split()[1])
    except FileNotFoundError:
        pass
    return peak

out = {}
for ctx in (8192, 131072):
    proc = subprocess.Popen([BIN, "-m", MODEL, "-c", str(ctx), "-t", "4", "--port", "18046"],
                            stdout=open(f"rss-server-{ctx}.log", "w"), stderr=subprocess.STDOUT)
    peak = 0
    for _ in range(90):
        time.sleep(2)
        peak = max(peak, peak_rss_kb(proc.pid))
        # ready check via log
        try:
            if "listening" in open(f"rss-server-{ctx}.log").read():
                # sample a bit more after ready
                for _ in range(5):
                    time.sleep(1)
                    peak = max(peak, peak_rss_kb(proc.pid))
                break
        except FileNotFoundError:
            pass
    out[str(ctx)] = {"peak_rss_kb": peak, "peak_rss_mib": round(peak / 1024, 1)}
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except Exception:
        proc.kill()
    time.sleep(2)

with open("rss.json", "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out, indent=1))
