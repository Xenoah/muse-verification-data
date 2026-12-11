import os, sys, time, json, statistics
os.environ["DIZIONE_DATA"] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "phonemizer")
import numpy as np
import onnxruntime as ort
import soundfile as sf
import dizione

HERE = os.path.dirname(os.path.abspath(__file__))
SENTENCES = [
    "Hello! This is tiny voca, a small text to speech model that runs on a phone or in a browser.",
    "The meeting moved to 3:30 pm on March 14th, so we have about 45 minutes left.",
    "Did you really think I would forget your birthday?",
    "She had never seen the sea before, and for a long while she stood at the edge of the water without saying a word.",
    "The quick brown fox jumps over the lazy dog.",
    "Artificial intelligence systems are becoming smaller and faster every year.",
    "Please call the office at nine o'clock tomorrow morning to confirm the delivery.",
    "When the train finally arrived, the platform was already crowded with tired passengers.",
]
VOICES = {"F2": 0, "M2": 1}

def synth(session, text, voice_id):
    phones = dizione.phonemize(text)
    one = lambda v: np.array([v], dtype=np.float32)
    audio, durations = session.run(None, {
        "tokens": np.array([phones.ids], dtype=np.int64),
        "stress": np.array([phones.stress], dtype=np.int64),
        "voice": np.array([voice_id], dtype=np.int64),
        "speed": one(1.0), "pitch_shift": one(0.0), "pitch_range": one(1.0),
    })
    return audio[0]

def main():
    results = {"environment": {}, "runs": []}
    import platform
    results["environment"] = {
        "python": sys.version.split()[0],
        "onnxruntime": ort.__version__,
        "cpu_model": open("/proc/cpuinfo").read().split("model name")[1].split(":")[1].split("\n")[0].strip(),
        "os_cpu_count": os.cpu_count(),
        "numpy": np.__version__,
    }
    # phonemize timing (outside ONNX)
    t0 = time.perf_counter()
    for s in SENTENCES:
        dizione.phonemize(s)
    results["phonemize_8sentences_sec"] = time.perf_counter() - t0

    for threads in [1, 2, 4]:
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = threads
        opts.inter_op_num_threads = 1
        session = ort.InferenceSession(os.path.join(HERE, "model.onnx"), sess_options=opts, providers=["CPUExecutionProvider"])
        # warmup
        synth(session, SENTENCES[0], 0)
        for voice_name, voice_id in VOICES.items():
            for idx, text in enumerate(SENTENCES):
                times = []
                audio = None
                for _ in range(3):
                    t0 = time.perf_counter()
                    audio = synth(session, text, voice_id)
                    times.append(time.perf_counter() - t0)
                dur_sec = len(audio) / 24000.0
                med = statistics.median(times)
                rec = {
                    "threads": threads, "voice": voice_name, "sentence_idx": idx,
                    "text": text, "audio_sec": round(dur_sec, 4),
                    "times_sec": [round(t, 4) for t in times],
                    "median_sec": round(med, 4),
                    "rtf_x": round(dur_sec / med, 2) if med > 0 else None,
                    "peak_abs": round(float(np.abs(audio).max()), 4),
                }
                results["runs"].append(rec)
                if threads == 4:
                    out = os.path.join(HERE, f"sample-{voice_name}-{idx}.wav")
                    a = audio * min(1.0, 0.99 / max(1e-9, float(np.abs(audio).max())))
                    sf.write(out, a, 24000)
        print(f"threads={threads} done", flush=True)
    # aggregates
    agg = {}
    for threads in [1, 2, 4]:
        rs = [r for r in results["runs"] if r["threads"] == threads]
        total_audio = sum(r["audio_sec"] for r in rs)
        total_time = sum(r["median_sec"] for r in rs)
        agg[str(threads)] = {
            "total_audio_sec": round(total_audio, 3),
            "total_median_time_sec": round(total_time, 3),
            "aggregate_rtf_x": round(total_audio / total_time, 2),
            "per_sentence_rtf_min": min(r["rtf_x"] for r in rs),
            "per_sentence_rtf_max": max(r["rtf_x"] for r in rs),
            "per_sentence_rtf_median": statistics.median([r["rtf_x"] for r in rs]),
        }
    results["aggregate"] = agg
    with open(os.path.join(HERE, "bench-results.json"), "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(json.dumps(agg, indent=2))

if __name__ == "__main__":
    main()
