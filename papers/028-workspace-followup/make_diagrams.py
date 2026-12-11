#!/usr/bin/env python3
import base64, json, subprocess, sys
from pathlib import Path
HELPER = Path.home() / "workspace/custom-connectors/custom.openai/bin/openai_call.py"
OUTDIR = Path.home() / "workspace/goals/goal/hidden_files/illustrations/2026-11-28-028"
OUTDIR.mkdir(parents=True, exist_ok=True)
STYLE = ("Flat minimal vector-style infographic diagram, dark slate background, "
         "teal and warm orange palette, clean layout, large clear sans-serif labels. ")
DIAGRAMS = {
 "diagram1-growth.png": STYLE + (
   "Title at top: 'Growth in 8 days: 3.58x'. "
   "Left box labeled '2026-11-16: 12,145,566,165 bytes'. Right box labeled '2026-11-24: 43,498,939,800 bytes'. "
   "Below, one large orange box labeled 'musio-bgm: 25,976,250,355 bytes, 82.9% of the growth, 59.7% of the total'. "
   "An arrow points from the left box to the right box. Keep all text exactly as written, no extra words."),
 "diagram2-extensions.png": STYLE + (
   "Title at top: 'Bytes by extension'. "
   "A horizontal bar chart with three bars. Long orange bar labeled '.wav: 23,226,040,244 bytes, 53.4%'. "
   "Medium teal bar labeled '.gguf: 7,457,519,768 bytes'. "
   "Short teal bar labeled '.mp3: 2,168,332,420 bytes'. "
   "Keep all text and numbers exactly as written, no extra words."),
}
for name, prompt in DIAGRAMS.items():
    body = {"model": "gpt-image-1.5", "prompt": prompt, "quality": "medium", "size": "1536x1024"}
    bf = OUTDIR / (name + ".json")
    bf.write_text(json.dumps(body, ensure_ascii=False))
    proc = subprocess.run([sys.executable, str(HELPER), "POST", "/v1/images/generations", "--body", str(bf)], capture_output=True, text=True, timeout=300)
    if proc.returncode != 0:
        print(name, "FAILED", proc.stderr[:500]); continue
    resp = json.loads(proc.stdout)
    (OUTDIR / name).write_bytes(base64.b64decode(resp["data"][0]["b64_json"]))
    bf.unlink()
    print(name, "OK")
