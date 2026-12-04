import time, json, pathlib, resource, sys
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

out = pathlib.Path(__file__).parent
THREADS = int(sys.argv[1]) if len(sys.argv) > 1 else 0  # 0 = ORT default; kokoro_onnx doesn't expose threads, record env
MODEL = str(out / "model_quantized.onnx")
VOICES = str(out / "voices-v1.0.bin")
kokoro = Kokoro(MODEL, VOICES) if pathlib.Path(VOICES).exists() else None
if kokoro is None:
    # fallback: single voice file path is not accepted by kokoro_onnx; handled by caller
    raise SystemExit("voices.bin missing")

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

def synth(text, voice="af_heart", lang="en-us", speed=1.0):
    t0 = time.perf_counter()
    samples, sr = kokoro.create(text, voice=voice, speed=speed, lang=lang)
    dt = time.perf_counter() - t0
    return np.asarray(samples, dtype=np.float32), sr, dt

rows = []
# warmup
s, sr, dt = synth(SENTENCES[0])
print("warmup", len(s) / sr, "s audio in", round(dt, 3), "s, sr", sr)
for i, text in enumerate(SENTENCES):
    samples, sr, dt = synth(text)
    dur = len(samples) / sr
    fn = out / f"sample-en-{i}.wav"
    sf.write(str(fn), samples, sr)
    rows.append({
        "idx": i, "text": text, "chars_no_space": len(text.replace(" ", "")),
        "chars_with_space": len(text), "audio_sec": round(dur, 4),
        "wall_sec": round(dt, 4), "rtf": round(dt / dur, 4) if dur else None,
        "sr": sr, "peak_abs": float(np.max(np.abs(samples))) if len(samples) else 0.0,
        "rms": float(np.sqrt(np.mean(samples ** 2))) if len(samples) else 0.0,
        "nonfinite": int((~np.isfinite(samples)).sum()),
    })
    print(rows[-1])
tot_audio = sum(r["audio_sec"] for r in rows)
tot_wall = sum(r["wall_sec"] for r in rows)
tot_chars = sum(r["chars_with_space"] for r in rows)
tot_chars_ns = sum(r["chars_no_space"] for r in rows)
summary = {
    "model": "model_quantized.onnx (onnx-community/Kokoro-82M-v1.0-ONNX)",
    "voice": "af_heart", "lang": "en-us", "n_sentences": len(rows),
    "total_audio_sec": round(tot_audio, 3), "total_wall_sec": round(tot_wall, 3),
    "aggregate_rtf": round(tot_wall / tot_audio, 4),
    "speed_x_realtime": round(tot_audio / tot_wall, 2),
    "chars_with_space_per_min_audio": round(tot_chars / tot_audio * 60, 1),
    "chars_no_space_per_min_audio": round(tot_chars_ns / tot_audio * 60, 1),
    "peak_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
    "rows": rows,
}
(out / "bench-results.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False))
print(json.dumps({k: v for k, v in summary.items() if k != "rows"}, indent=1))
