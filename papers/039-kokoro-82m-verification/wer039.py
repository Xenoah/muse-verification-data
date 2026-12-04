import json, pathlib, re
from faster_whisper import WhisperModel

out = pathlib.Path(__file__).parent
model_dir = pathlib.Path.home() / "workspace/goals/goal/hidden_files/audit-033/whisper-tiny.en"
model = WhisperModel(str(model_dir), device="cpu", compute_type="int8")
REFS = [
    "The quick brown fox jumps over the lazy dog.",
    "Artificial intelligence systems are now running on ordinary laptop computers.",
    "In November, the research team published its measurements for everyone to check.",
    "Please remember to water the plants while I am away next week.",
    "The train to the city centre leaves from platform four at nine fifteen.",
    "She sells seashells by the seashore, and the shells she sells are surely seashells.",
    "Our quarterly report shows that revenue grew by twelve percent compared with last year.",
    "To bake the bread, preheat the oven to two hundred degrees and wait for thirty minutes.",
]

def norm(s):
    s = s.lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return s.split()

def wer(ref, hyp):
    r, h = norm(ref), norm(hyp)
    d = [[0] * (len(h) + 1) for _ in range(len(r) + 1)]
    for i in range(len(r) + 1): d[i][0] = i
    for j in range(len(h) + 1): d[0][j] = j
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i][j] = min(d[i-1][j] + 1, d[i][j-1] + 1, d[i-1][j-1] + (r[i-1] != h[j-1]))
    return d[len(r)][len(h)], len(r)

rows, tot_err, tot_words = [], 0, 0
for i, ref in enumerate(REFS):
    import soundfile as _sf; _audio, _sr = _sf.read(str(out / f"sample-en-{i}.wav"), dtype="float32"); segs, info = model.transcribe(_audio, language="en")
    hyp = " ".join(s.text for s in segs).strip()
    e, n = wer(ref, hyp)
    tot_err += e; tot_words += n
    rows.append({"idx": i, "ref": ref, "hyp": hyp, "errors": e, "words": n, "wer": round(e / n, 4)})
    print(rows[-1], flush=True)
res = {"asr": "faster-whisper tiny.en (int8, cpu)", "total_errors": tot_err, "total_words": tot_words,
       "wer": round(tot_err / tot_words, 4), "rows": rows}
(out / "wer-results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
print("WER", res["wer"], tot_err, "/", tot_words)
