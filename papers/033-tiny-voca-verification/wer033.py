import json, re, sys
from faster_whisper import WhisperModel
from bench033 import SENTENCES
import jiwer

model = WhisperModel("whisper-tiny.en", device="cpu", compute_type="int8", cpu_threads=2)
def norm(t):
    t = t.lower()
    t = re.sub(r"[^a-z0-9' ]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    # expand the one numeric form in sentence 2 to spoken form as reference variant
    return t
rows = []
for voice in ["F2", "M2"]:
    for i, ref in enumerate(SENTENCES):
        import soundfile as sf
        audio, sr = sf.read(f"sample-{voice}-{i}.wav", dtype="float32")
        segs, info = model.transcribe(audio, language="en", beam_size=1)
        hyp = " ".join(s.text for s in segs).strip()
        rows.append({"voice": voice, "idx": i, "ref": ref, "hyp": hyp})
        print(voice, i, hyp, flush=True)
# WER with numeric sentence handled: sentence idx1 contains "3:30 pm" and "March 14th" and "45"
# compute WER both raw-normalized and with that sentence excluded, report both transparently
def wer_of(subset):
    refs = [norm(r["ref"]) for r in subset]
    hyps = [norm(r["hyp"]) for r in subset]
    return jiwer.wer(refs, hyps)
allw = wer_of(rows)
excl = wer_of([r for r in rows if r["idx"] != 1])
out = {"asr": "faster-whisper tiny.en int8 (NOT the small.en used on the model card)", "wer_all_16": round(allw, 4), "wer_excluding_numeric_sentence_idx1": round(excl, 4), "rows": rows}
json.dump(out, open("wer-results.json", "w"), indent=2, ensure_ascii=False)
print(json.dumps({k: out[k] for k in out if k != "rows"}, indent=2))
