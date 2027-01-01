#!/usr/bin/env python3
"""Official runner: start llama-server, climb L0-L7, save to runs-official/<date>-<slug>/.
Memory: poll server process VmRSS every 0.5s, record peak."""
import json, os, subprocess, sys, threading, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness import run_rung
from tasks import RUNGS

BIN = os.path.expanduser("~/workspace/research-002/llama.cpp/build-20261228/bin/llama-server")
MODEL = os.path.expanduser("~/workspace/research-002/models/Ministral-3-3B-Instruct-2512-Q4_K_M.gguf")
PORT = 18099
RUN_DIR = os.path.join(HERE, "runs-official", "2027-01-01-ministral-3-3b-instruct-2512")

peak_rss_kb = [0]
stop_flag = [False]

def poll_rss(pid):
    while not stop_flag[0]:
        try:
            with open(f"/proc/{pid}/status") as f:
                for line in f:
                    if line.startswith("VmRSS:"):
                        kb = int(line.split()[1])
                        if kb > peak_rss_kb[0]:
                            peak_rss_kb[0] = kb
                        break
        except Exception:
            pass
        time.sleep(0.5)

def wait_health(timeout=180):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=5) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(2)
    return False

def main():
    os.makedirs(RUN_DIR, exist_ok=True)
    server_log = open(os.path.join(RUN_DIR, "server.log"), "w")
    proc = subprocess.Popen(
        [BIN, "-m", MODEL, "--host", "127.0.0.1", "--port", str(PORT),
         "-c", "8192", "-t", "4", "--jinja", "--alias", "local-model"],
        stdout=server_log, stderr=subprocess.STDOUT)
    th = threading.Thread(target=poll_rss, args=(proc.pid,), daemon=True)
    th.start()
    try:
        if not wait_health():
            print("SERVER FAILED TO START"); return 1
        print(f"server up pid={proc.pid} run_dir={RUN_DIR}", flush=True)
        results = []
        for rung in RUNGS:
            sandbox = os.path.join(RUN_DIR, "sandbox-" + rung["id"])
            print(f"--- {rung['id']} {rung['title']} ...", flush=True)
            res = run_rung(rung, sandbox)
            with open(os.path.join(RUN_DIR, f"transcript-{rung['id']}.json"), "w") as f:
                json.dump(res, f, ensure_ascii=False, indent=1)
            results.append({k: res[k] for k in ("rung", "title", "axis", "passed", "check_detail", "stats")})
            s = res["stats"]
            print(f"    passed={res['passed']} turns={s['turns']} attempts={s['tool_attempts']} valid={s['tool_valid_json']} invalid={s['tool_invalid_json']} wall={s['wall_seconds']}s :: {res['check_detail']}", flush=True)
        stop_flag[0] = True
        summary = {"model": "Ministral-3-3B-Instruct-2512 Q4_K_M (GGUF, mistralai official)",
                   "model_file": MODEL,
                   "model_size_bytes": os.path.getsize(MODEL),
                   "model_sha256": __import__("hashlib").sha256(open(MODEL,"rb").read()).hexdigest(),
                   "tasks_py_sha256": "1b66a1739560843b5e91023bb098c95e6861f10adc21118e6ee4c763106782c0",
                   "server": "llama.cpp llama-server (version 0.9.0-dev, build 1, commit 827466b)",
                   "ctx": 8192, "threads": 4, "temperature": 0.1, "seed": 42,
                   "server_peak_rss_kb": peak_rss_kb[0],
                   "server_peak_rss_mb": round(peak_rss_kb[0]/1024, 1) if peak_rss_kb[0] else None,
                   "results": results}
        with open(os.path.join(RUN_DIR, "results.json"), "w") as f:
            json.dump(summary, f, ensure_ascii=False, indent=1)
        print("DONE", RUN_DIR, "peak_rss_mb", summary["server_peak_rss_mb"])
        return 0
    finally:
        stop_flag[0] = True
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except Exception:
            proc.kill()
        server_log.close()

if __name__ == "__main__":
    sys.exit(main())
