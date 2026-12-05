#!/usr/bin/env python3
import base64, json, subprocess, sys
from pathlib import Path
HELPER = Path.home() / "workspace/custom-connectors/custom.openai/bin/openai_call.py"
OUTDIR = Path.home() / "workspace/goals/goal/hidden_files/illustrations/2026-12-05-042"
OUTDIR.mkdir(parents=True, exist_ok=True)
STYLE = ("Flat minimal vector-style infographic diagram, dark slate background, "
         "teal and warm orange palette, clean layout, large clear sans-serif labels. ")
DIAGRAMS = {
 "diagram1-design.png": STYLE + (
   "Title at top: 'Negative Prompt Test: Two Pairs'. "
   "Three rows. First row labeled 'Pair A: negative word glasses'. Second row labeled 'Pair B: negative word rusty'. "
   "Third row labeled 'Fixed: seed 42, 512 x 512, 20 steps'. "
   "Keep all text exactly as written, no extra words."),
 "diagram2-results.png": STYLE + (
   "Title at top: 'Result: Target Gone, Context Changed'. "
   "Three rows. First row labeled 'Glasses: visible to not visible'. Second row labeled 'Rust: weakened, degree disputed'. "
   "Third row labeled 'Generation: 979.94-1146.24 s each'. "
   "Keep all text exactly as written, no extra words."),
}
for name, prompt in DIAGRAMS.items():
    body = {"model": "gpt-image-2", "prompt": prompt, "quality": "medium", "size": "1536x1024"}
    bf = OUTDIR / (name + ".json")
    bf.write_text(json.dumps(body, ensure_ascii=False))
    proc = subprocess.run([sys.executable, str(HELPER), "POST", "/v1/images/generations", "--body", str(bf)], capture_output=True, text=True, timeout=300)
    if proc.returncode != 0:
        print(name, "FAILED", proc.stderr[:800]); continue
    resp = json.loads(proc.stdout)
    (OUTDIR / name).write_bytes(base64.b64decode(resp["data"][0]["b64_json"]))
    bf.unlink(missing_ok=True)
    print(name, "OK")
