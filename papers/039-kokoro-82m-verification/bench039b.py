import time, json, pathlib, resource
import numpy as np
import soundfile as sf
import onnxruntime as ort
from kokoro_onnx import Kokoro

out = pathlib.Path(__file__).parent
SENTENCES = [
    "The quick brown fox jumps over the lazy dog.",
    "Artificial intelligence systems are now running on ordinary laptop computers.",
    "In November, the research team published its measurements for everyone to check.",
    "Please remember to water the plants while I am away next week.",
    "The train to the city centre leaves from platform four at nine fifteen.",
    "She sells seashells by the seashore, and the shells she sells are surely seashells.",
    "Our quarterly report shows that revenue grew by twelve percent compared with last year.",
    "To bake the bread, preheat the oven to two hundred degrees and wait for thirty minutes.",
]

def run(kokoro, texts, tag, voice="af_heart", lang="en-us"):
    rows = []
    s, sr = kokoro.create(texts[0], voice=voice, lang=lang)  # warmup (also timed separately not counted)
    for i, text in enumerate(texts):
        t0 = time.perf_counter()
        samples, sr = kokoro.create(text, voice=voice, lang=lang)
        dt = time.perf_counter() - t0
        samples = np.asarray(samples, dtype=np.float32)
        dur = len(samples) / sr
        rows.append({"idx": i, "chars_with_space": len(text), "audio_sec": round(dur, 4),
                     "wall_sec": round(dt, 4), "rtf": round(dt / dur, 4), "sr": sr,
                     "nonfinite": int((~np.isfinite(samples)).sum())})
        print(tag, rows[-1], flush=True)
    ta = sum(r["audio_sec"] for r in rows); tw = sum(r["wall_sec"] for r in rows)
    tc = sum(r["chars_with_space"] for r in rows)
    return {"tag": tag, "n": len(rows), "total_audio_sec": round(ta, 3), "total_wall_sec": round(tw, 3),
            "aggregate_rtf": round(tw / ta, 4), "speed_x_realtime": round(ta / tw, 2),
            "chars_with_space_per_min_audio": round(tc / ta * 60, 1), "rows": rows}

results = {}
# fp32, ORT default threads
k_fp32 = Kokoro(str(out / "model.onnx"), str(out / "voices-v1.0.bin"))
results["fp32_default_threads"] = run(k_fp32, SENTENCES, "fp32-default")
del k_fp32
# quantized, 1 thread via explicit session
opts = ort.SessionOptions(); opts.intra_op_num_threads = 1; opts.inter_op_num_threads = 1
sess = ort.InferenceSession(str(out / "model_quantized.onnx"), sess_options=opts, providers=["CPUExecutionProvider"])
k_q1 = Kokoro.from_session(sess, str(out / "voices-v1.0.bin"))
results["quantized_1thread"] = run(k_q1, SENTENCES[:4], "q-1thread")
del k_q1, sess
# Japanese probe with quantized default session (qualitative)
k_q = Kokoro(str(out / "model_quantized.onnx"), str(out / "voices-v1.0.bin"))
ja_texts = ["今日は良い天気ですね。", "人工知能の研究は急速に進歩しています。"]
ja_rows = []
for i, text in enumerate(ja_texts):
    try:
        t0 = time.perf_counter()
        samples, sr = k_q.create(text, voice="jf_alpha", lang="ja")
        dt = time.perf_counter() - t0
        samples = np.asarray(samples, dtype=np.float32)
        sf.write(str(out / f"sample-ja-{i}.wav"), samples, sr)
        ja_rows.append({"idx": i, "text": text, "audio_sec": round(len(samples) / sr, 4),
                        "wall_sec": round(dt, 4), "rtf": round(dt / (len(samples) / sr), 4), "sr": sr,
                        "nonfinite": int((~np.isfinite(samples)).sum()),
                        "peak_abs": float(np.max(np.abs(samples))) if len(samples) else 0.0})
    except Exception as e:
        ja_rows.append({"idx": i, "text": text, "error": repr(e)})
    print("ja", ja_rows[-1], flush=True)
results["japanese_probe"] = {"voice": "jf_alpha", "lang": "ja (kokoro-onnx espeak route)", "rows": ja_rows}
results["peak_rss_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
(out / "bench-results-b.json").write_text(json.dumps(results, indent=1, ensure_ascii=False))
print("saved bench-results-b.json")
