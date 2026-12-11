import hashlib, io, json, struct, time
import numpy as np, linnet_tts, soundfile as sf

m = linnet_tts.Model("local/linnet-en-35m.fp16.safetensors", "local/tokenizer.model")
v = m.load_voice("local/voices/linnet-en-f1.npy")
res = {"sample_rate": m.sample_rate, "samples_per_step": m.samples_per_step, "output_delay": m.output_delay,
       "prepared": bool(m.is_prepared(v))}
REF_TEXT = "The quick brown fox jumps over the lazy dog."

def wav_bytes(audio):
    b = io.BytesIO(); sf.write(b, audio, 24000, subtype="PCM_16", format="WAV"); return b.getvalue()

# 1) reference MD5 (threads=1, seed 0, defaults)
m.set_threads(1)
a = m.synthesize(REF_TEXT, v, temp=0.3, cfg=2.0, seed=0)
wb = wav_bytes(a)
res["reference"] = {"samples": int(len(a)), "md5": hashlib.md5(wb).hexdigest(),
                    "expected_md5": "b642e8aa7bbb37bfbd844da7ec38a72b", "expected_samples": 61440}
res["reference"]["match"] = res["reference"]["md5"] == res["reference"]["expected_md5"]

# 2) bit-identity across thread counts + repeat determinism
m.set_threads(4)
a4 = m.synthesize(REF_TEXT, v, temp=0.3, cfg=2.0, seed=0)
m.set_threads(1)
a1b = m.synthesize(REF_TEXT, v, temp=0.3, cfg=2.0, seed=0)
res["bit_identity"] = {"t1_vs_t4_exact": bool(np.array_equal(a, a4)),
                       "t1_repeat_exact": bool(np.array_equal(a, a1b)),
                       "max_abs_diff_t1_t4": float(np.max(np.abs(a - a4)))}

# 3) streaming: chunk structure, prime time, per-step times, streaming==synthesize
for threads in (1, 4):
    primes, step_times, firsts = [], [], []
    chunk_sizes = None; streamed = None
    for rep in range(5):
        s = m.session(v, temp=0.3, cfg=2.0, seed=0, threads=threads)
        t0 = time.perf_counter(); s.prime(REF_TEXT); primes.append(time.perf_counter() - t0)
        chunks = []; t_first = None; prev = time.perf_counter()
        while True:
            c = s.step()
            now = time.perf_counter()
            if c is None: break
            if t_first is None: t_first = now - t0
            step_times.append(now - prev); prev = now
            chunks.append(c)
        firsts.append(t_first)
        if rep == 0:
            chunk_sizes = [int(len(c)) for c in chunks]
            streamed = np.concatenate(chunks)
    res[f"stream_t{threads}"] = {
        "prime_ms_median": float(np.median(primes) * 1000),
        "first_audio_ms_median": float(np.median(firsts) * 1000),
        "step_ms_median": float(np.median(step_times) * 1000),
        "step_ms_mean": float(np.mean(step_times) * 1000),
        "n_steps": len(chunk_sizes), "chunk_sizes_first3": chunk_sizes[:3], "chunk_size_last": chunk_sizes[-1],
        "last_chunk_all_zero": bool(np.all(streamed[-720:] == 0)),
        "stream_equals_synthesize": bool(np.array_equal(streamed, a)),
    }
print(json.dumps(res, indent=1))
json.dump(res, open("bench-results.json", "w"), indent=1)
