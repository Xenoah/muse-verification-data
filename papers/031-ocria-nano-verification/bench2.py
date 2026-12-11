#!/usr/bin/env python3
"""Second pass: internal pipeline times (stderr 'total:' line) for both backends,
plus exact char diffs, plus a 10-page throughput run."""
import json, os, subprocess, time, re, difflib

BASE = os.path.dirname(__file__)
LIT = os.path.join(BASE, "venv/bin/lit")
TESTS = os.path.join(BASE, "tests")

def run(pdf, backend):
    cmd = ["taskset", "-c", "0", LIT, "parse", pdf, "--format", "text",
           "--ocr-backend", backend, "--num-workers", "1"]
    t0 = time.perf_counter()
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    wall = (time.perf_counter() - t0) * 1000
    m = re.search(r"\[liteparse\] total: ([\d.]+)ms", r.stderr)
    ocr = re.search(r"\[liteparse\] ocr: ([\d.]+)ms", r.stderr)
    return {"wall_ms": round(wall, 1), "internal_total_ms": float(m.group(1)) if m else None,
            "internal_ocr_ms": float(ocr.group(1)) if ocr else None,
            "stdout": r.stdout, "rc": r.returncode}

gt = json.load(open(os.path.join(TESTS, "ground_truth.json"), encoding="utf-8"))
res = {"docs": {}}
for doc, key in [("page_en.pdf", "en"), ("page_jp.pdf", "jp")]:
    pdf = os.path.join(TESTS, doc)
    res["docs"][doc] = {}
    for backend in ["ocria-nano", "tesseract"]:
        runs = [run(pdf, backend) for _ in range(3)]
        for r in runs:
            print(doc, backend, r["wall_ms"], r["internal_total_ms"], flush=True)
        med_wall = sorted(r["wall_ms"] for r in runs)[1]
        med_int = sorted(r["internal_total_ms"] for r in runs)[1]
        out = runs[-1]["stdout"]
        # char diff vs GT (whitespace-normalized)
        a = re.sub(r"\s+", "", gt[key]); b = re.sub(r"\s+", "", out)
        diff = [d for d in difflib.ndiff(a, b) if d[0] != " "]
        res["docs"][doc][backend] = {"wall_median_ms": med_wall, "internal_median_ms": med_int,
                                     "runs": [{k: r[k] for k in ("wall_ms", "internal_total_ms", "internal_ocr_ms")} for r in runs],
                                     "output": out, "char_diff_ops": diff[:40]}

# 10-page throughput: concatenate EN page x10 via PIL PDFs? Use python: merge with pypdf if available, else use lit batch.
# Simple: create 10-page PDF by saving multi-frame PDF from PIL images.
from PIL import Image
img = Image.open(os.path.join(TESTS, "page_en.png"))
multi = os.path.join(TESTS, "page_en_x10.pdf")
img.save(multi, "PDF", resolution=150.0, save_all=True, append_images=[img] * 9)
for backend in ["ocria-nano", "tesseract"]:
    r = run(multi, backend)
    print("x10", backend, r["wall_ms"], r["internal_total_ms"], flush=True)
    res.setdefault("x10", {})[backend] = {"wall_ms": r["wall_ms"], "internal_total_ms": r["internal_total_ms"],
                                          "internal_per_page_ms": (r["internal_total_ms"] / 10 if r["internal_total_ms"] else None)}

json.dump(res, open(os.path.join(BASE, "bench2-results.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("saved")
