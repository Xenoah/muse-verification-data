#!/usr/bin/env python3
"""Paper 053 probe: run llama-server with --embedding for one GGUF, embed the
probe corpus, and report dimension, per-request latency, retrieval metrics,
hard-negative margin, and (optionally) vectors for cross-quant fidelity.
Usage: probe053.py <model.gguf> <port> <out.json> [--save-vectors vectors.json]
Own code; talks only to a localhost server it starts itself."""
import json, math, os, subprocess, sys, time, urllib.request

BIN = os.path.expanduser("~/workspace/goals/goal/hidden_files/audit-046/llama-b12934/llama-server")
HERE = os.path.dirname(os.path.abspath(__file__))
model, port, out_path = sys.argv[1], int(sys.argv[2]), sys.argv[3]
save_vectors = None
if "--save-vectors" in sys.argv:
    save_vectors = sys.argv[sys.argv.index("--save-vectors") + 1]

corpus = json.load(open(os.path.join(HERE, "probe-corpus.json")))
texts = corpus["fidelity_texts"] + [p["text"] for p in corpus["passages"]] + [q["text"] for q in corpus["queries"]]
labels = (["fid:%02d" % i for i in range(len(corpus["fidelity_texts"]))]
          + ["pass:" + p["id"] for p in corpus["passages"]]
          + ["query:" + q["id"] for q in corpus["queries"]])

t0 = time.time()
proc = subprocess.Popen([BIN, "-m", model, "--embedding", "--pooling", "mean",
                         "-c", "512", "-t", "4", "--port", str(port), "--host", "127.0.0.1"],
                        stdout=open(out_path + ".server.log", "w"), stderr=subprocess.STDOUT)
try:
    # wait for health
    ready_ms = None
    for _ in range(240):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2) as r:
                if r.status == 200:
                    ready_ms = (time.time() - t0) * 1000
                    break
        except Exception:
            time.sleep(0.5)
    if ready_ms is None:
        raise RuntimeError("server did not become ready")

    vectors, latencies = {}, []
    for lab, txt in zip(labels, texts):
        body = json.dumps({"input": txt}).encode()
        req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/embeddings",
                                     data=body, headers={"Content-Type": "application/json"})
        s = time.time()
        with urllib.request.urlopen(req, timeout=120) as r:
            resp = json.load(r)
        latencies.append((time.time() - s) * 1000)
        vectors[lab] = resp["data"][0]["embedding"]

    def cos(a, b):
        return sum(x * y for x, y in zip(a, b)) / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))

    dims = {len(v) for v in vectors.values()}
    norms = [math.sqrt(sum(x * x for x in v)) for v in vectors.values()]
    passage_ids = [p["id"] for p in corpus["passages"]]
    per_query, margins = [], []
    for q in corpus["queries"]:
        qv = vectors["query:" + q["id"]]
        scored = sorted(((cos(qv, vectors["pass:" + pid]), pid) for pid in passage_ids), reverse=True)
        rank = [pid for _, pid in scored].index(q["gold"]) + 1
        gold_cos = dict((pid, c) for c, pid in scored)[q["gold"]]
        best_neg = max(c for c, pid in scored if pid != q["gold"])
        margins.append(gold_cos - best_neg)
        per_query.append({"id": q["id"], "kind": q["kind"], "gold": q["gold"], "rank": rank,
                          "top1": scored[0][1], "gold_cos": round(gold_cos, 4),
                          "best_negative_cos": round(best_neg, 4), "margin": round(gold_cos - best_neg, 4)})
    n = len(per_query)
    result = {
        "model": os.path.basename(model), "server_ready_ms": round(ready_ms, 1),
        "dims": sorted(dims), "norm_min": round(min(norms), 4), "norm_max": round(max(norms), 4),
        "latency_ms_all_texts": [round(x, 1) for x in latencies],
        "latency_ms_median_all": round(sorted(latencies)[len(latencies) // 2], 1),
        "query_latency_ms": [round(latencies[len(corpus["fidelity_texts"]) + len(passage_ids) + i], 1) for i in range(n)],
        "recall_at_1": sum(1 for q in per_query if q["rank"] == 1) / n,
        "mrr_at_10": sum(1.0 / q["rank"] if q["rank"] <= 10 else 0.0 for q in per_query) / n,
        "mean_margin": round(sum(margins) / n, 4),
        "per_query": per_query,
    }
    with open(f"/proc/{proc.pid}/status") as f:
        for line in f:
            if line.startswith("VmHWM"):
                result["server_vmhwm_kib"] = int(line.split()[1])
    json.dump(result, open(out_path, "w"), ensure_ascii=False, indent=1)
    if save_vectors:
        json.dump(vectors, open(save_vectors, "w"))
    print(json.dumps(result, ensure_ascii=False, indent=1))
finally:
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except Exception:
        proc.kill()
