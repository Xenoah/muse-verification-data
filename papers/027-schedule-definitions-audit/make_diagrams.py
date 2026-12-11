#!/usr/bin/env python3
import base64, json, subprocess, sys
from pathlib import Path
HELPER = Path.home() / "workspace/custom-connectors/custom.openai/bin/openai_call.py"
OUTDIR = Path.home() / "workspace/goals/goal/hidden_files/illustrations/2026-11-28-027"
OUTDIR.mkdir(parents=True, exist_ok=True)
STYLE = ("Flat minimal vector-style infographic diagram, dark slate background, "
         "teal and warm orange palette, clean layout, large clear sans-serif labels. ")
DIAGRAMS = {
 "diagram1-reconciliation.png": STYLE + (
   "Title at top: 'Two counts, one gap of 22'. "
   "Left box labeled 'Ledger: 51 jobs'. Right box labeled 'Files on disk (current): 29 jobs'. "
   "Between them a bracket labeled 'Gap: 22'. "
   "Below, an equation in three boxes: 'System jobs without files: 26' minus 'Expired one-shot files left behind: 4' equals '22'. "
   "Arrows point from both top boxes down to the equation. Keep all text exactly as written, no extra words."),
 "diagram2-firing-share.png": STYLE + (
   "Title at top: 'Who fires most often?'. "
   "A horizontal bar chart with two bars. Long orange bar labeled 'Interval jobs: 6 jobs, 208 fires per day, 92.7%'. "
   "Short teal bar labeled 'All other jobs: 16.29 fires per day, 7.3%'. "
   "Caption at bottom: 'Total estimate: 224.29 fires per day'. Keep all text and numbers exactly as written, no extra words."),
}
for name, prompt in DIAGRAMS.items():
    body = {"model": "gpt-image-1.5", "prompt": prompt, "quality": "medium", "size": "1536x1024"}
    bf = OUTDIR / (name + ".json")
    bf.write_text(json.dumps(body, ensure_ascii=False))
    proc = subprocess.run([sys.executable, str(HELPER), "POST", "/v1/images/generations", "--body", str(bf)], capture_output=True, text=True, timeout=300)
    if proc.returncode != 0:
        print(name, "FAILED", proc.stderr[:300]); continue
    resp = json.loads(proc.stdout)
    (OUTDIR / name).write_bytes(base64.b64decode(resp["data"][0]["b64_json"]))
    bf.unlink()
    print(name, "OK")
