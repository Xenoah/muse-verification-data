#!/usr/bin/env python3
"""Benchmark lit parse on 1 core (taskset -c 0), 3 runs per doc, compute CER."""
import json, os, subprocess, time, re

BASE = os.path.dirname(__file__)
LIT = os.path.join(BASE, "venv/bin/lit")
TESTS = os.path.join(BASE, "tests")

def levenshtein(a, b):
    m, n = len(a), len(b)
    dp = list(range(n + 1))
    for i in range(1, m + 1):
        prev = dp[0]; dp[0] = i
        for j in range(1, n + 1):
            cur = dp[j]
            dp[j] = min(dp[j] + 1, dp[j-1] + 1, prev + (0 if a[i-1] == b[j-1] else 1))
            prev = cur
    return dp[n]

def norm(s):
    return re.sub(r"\s+", "", s).strip()

def run_one(pdf, backend, workers="1"):
    cmd = ["taskset", "-c", "0", LIT, "parse", pdf, "--format", "text",
           "--ocr-backend", backend, "--num-workers", workers]
    t0 = time.perf_counter()
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    dt = (time.perf_counter() - t0) * 1000
    return dt, r.stdout, r.stderr, r.returncode

gt = json.load(open(os.path.join(TESTS, "ground_truth.json"), encoding="utf-8"))
docs = {"page_en.pdf": gt["en"], "page_jp.pdf": gt["jp"], "page_table.pdf": gt["table"]}
results = {"env": {}, "runs": []}
results["env"] = {"cpu": "AMD EPYC 9D25 (VM, shared ~1.5 vCPU allocation, taskset pinned to 1 core)",
                  "liteparse_version": subprocess.run([LIT, "--version"], capture_output=True, text=True).stdout.strip()}

for doc, truth in docs.items():
    pdf = os.path.join(TESTS, doc)
    for backend in ["ocria-nano"]:
        times, outs = [], []
        for i in range(3):
            dt, out, err, rc = run_one(pdf, backend)
            times.append(round(dt, 1)); outs.append(out)
            print(f"{doc} {backend} run{i+1}: {dt:.0f} ms rc={rc} outlen={len(out)} err={err[:120]!r}", flush=True)
        best_out = outs[-1]
        cer = levenshtein(norm(truth), norm(best_out)) / max(1, len(norm(truth)))
        results["runs"].append({"doc": doc, "backend": backend, "times_ms": times,
                                "median_ms": sorted(times)[1], "cer_vs_gt_maintext": round(cer, 4),
                                "output": best_out})
        if doc == "page_table.pdf":
            cells = gt["table_cells"]
            hit = sum(1 for c in cells if c in best_out)
            results["runs"][-1]["table_cells_found"] = f"{hit}/{len(cells)}"

# tesseract backend attempt (expected: binary may be missing)
try:
    dt, out, err, rc = run_one(os.path.join(TESTS, "page_en.pdf"), "tesseract")
    results["tesseract_attempt"] = {"ms": round(dt,1), "rc": rc, "stderr_head": err[:300], "outlen": len(out)}
    print("tesseract attempt:", results["tesseract_attempt"])
except Exception as e:
    results["tesseract_attempt"] = {"error": str(e)}

json.dump(results, open(os.path.join(BASE, "bench-results.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("saved bench-results.json")
