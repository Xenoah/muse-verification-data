import os, sys, time, json, statistics, hashlib
os.environ["DIZIONE_DATA"] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "phonemizer")
import numpy as np
import onnxruntime as ort
import soundfile as sf
import dizione
from bench033 import SENTENCES, VOICES

HERE = os.path.dirname(os.path.abspath(__file__))

def run_once(session, phones, voice_id):
    one = lambda v: np.array([v], dtype=np.float32)
    audio, durations = session.run(None, {
        "tokens": np.array([phones.ids], dtype=np.int64),
        "stress": np.array([phones.stress], dtype=np.int64),
        "voice": np.array([voice_id], dtype=np.int64),
        "speed": one(1.0), "pitch_shift": one(0.0), "pitch_range": one(1.0),
    })
    return audio[0]

def main():
    # phonemize timing per sentence
    phon = {}
    phones_cache = {}
    for idx, text in enumerate(SENTENCES):
        ts = []
        for _ in range(3):
            t0 = time.perf_counter(); p = dizione.phonemize(text); ts.append(time.perf_counter() - t0)
        phon[str(idx)] = round(statistics.median(ts), 4)
        phones_cache[idx] = p
    results = {"phonemize_median_sec_per_sentence": phon,
               "phonemize_total_8": round(sum(phon.values()), 4), "runs": []}
    hashes = {}
    for threads in [1, 2, 4]:
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = threads
        opts.inter_op_num_threads = 1
        session = ort.InferenceSession(os.path.join(HERE, "model.onnx"), sess_options=opts, providers=["CPUExecutionProvider"])
        run_once(session, phones_cache[0], 0)  # warmup
        for voice_name, voice_id in VOICES.items():
            for idx, text in enumerate(SENTENCES):
                times = []; audio = None
                for _ in range(3):
                    t0 = time.perf_counter(); audio = run_once(session, phones_cache[idx], voice_id); times.append(time.perf_counter() - t0)
                dur = len(audio) / 24000.0; med = statistics.median(times)
                results["runs"].append({"threads": threads, "voice": voice_name, "sentence_idx": idx,
                    "audio_sec": round(dur, 4), "times_sec": [round(t, 4) for t in times],
                    "median_sec": round(med, 4), "rtf_x": round(dur/med, 2),
                    "peak_abs": round(float(np.abs(audio).max()), 4)})
                if idx == 3 and voice_name == "F2":
                    hashes[str(threads)] = hashlib.sha256(audio.tobytes()).hexdigest()[:16]
        print(f"threads={threads} done", flush=True)
    agg = {}
    for threads in [1, 2, 4]:
        rs = [r for r in results["runs"] if r["threads"] == threads]
        ta = sum(r["audio_sec"] for r in rs); tt = sum(r["median_sec"] for r in rs)
        agg[str(threads)] = {"total_audio_sec": round(ta, 3), "total_median_time_sec": round(tt, 3),
            "aggregate_rtf_x": round(ta/tt, 2),
            "per_sentence_rtf_min": min(r["rtf_x"] for r in rs), "per_sentence_rtf_max": max(r["rtf_x"] for r in rs),
            "per_sentence_rtf_median": statistics.median([r["rtf_x"] for r in rs]),
            "e2e_rtf_with_phonemize": round(ta/(tt + sum(phon.values())), 2)}
    results["aggregate"] = agg
    results["waveform_sha256_first16_sentence3_F2_by_threads"] = hashes
    info = sf.info(os.path.join(HERE, "sample-F2-0.wav"))
    results["sample_wav_samplerate"] = info.samplerate
    json.dump(results, open(os.path.join(HERE, "bench-results-v2.json"), "w"), indent=2, ensure_ascii=False)
    print(json.dumps(agg, indent=2)); print(hashes); print("sr", info.samplerate)

if __name__ == "__main__":
    main()
