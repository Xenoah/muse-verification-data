#!/usr/bin/env python3
import base64, json, subprocess, sys
from pathlib import Path
HELPER = Path.home() / "workspace/custom-connectors/custom.openai/bin/openai_call.py"
OUTDIR = Path.home() / "workspace/goals/goal/hidden_files/illustrations/2026-12-05-041"
OUTDIR.mkdir(parents=True, exist_ok=True)
STYLE = ("Flat minimal vector-style infographic diagram, dark slate background, "
         "teal and warm orange palette, clean layout, large clear sans-serif labels. ")
DIAGRAMS = {
 "diagram1-census.png": STYLE + (
   "Title at top: 'Parameter Census: Exact Match'. "
   "Three rows. First row labeled 'Total: 41,425,219'. Second row labeled 'Flow LM: 31,523,521'. "
   "Third row labeled 'Codec Decoder: 9,901,698'. "
   "Below, a small box labeled 'Text table: 6001 x 512'. "
   "Keep all text exactly as written, no extra words."),
 "diagram2-rtf.png": STYLE + (
   "Title at top: 'RTF: Slower With More Threads'. "
   "Three horizontal bars. First bar labeled '1 thread: 14.5-15.0%'. Second bar labeled '4 threads: 18.9-23.2%'. "
   "Third bar labeled 'Real time limit: 100%'. "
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
