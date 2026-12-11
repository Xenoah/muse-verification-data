import hashlib, json, struct
import numpy as np, linnet_tts
m = linnet_tts.Model("local/linnet-en-35m.fp16.safetensors", "local/tokenizer.model")
v = m.load_voice("local/voices/linnet-en-f1.npy")
m.set_threads(1)
a = m.synthesize("The quick brown fox jumps over the lazy dog.", v, temp=0.3, cfg=2.0, seed=0)
pcm = (np.clip(a, -1.0, 1.0) * 32767.0).round().astype("<i2")
data = pcm.tobytes()
hdr = b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 24000, 48000, 2, 16) + b"data" + struct.pack("<I", len(data))
wav = hdr + data
out = {"samples": int(len(a)), "header_bytes": len(hdr), "md5_manual44": hashlib.md5(wav).hexdigest(),
       "expected_md5": "b642e8aa7bbb37bfbd844da7ec38a72b"}
out["match"] = out["md5_manual44"] == out["expected_md5"]
# also quantify how close the PCM is to a hypothetical differing trajectory: not knowable; record max abs sample
out["audio_max_abs"] = float(np.max(np.abs(a)))
print(json.dumps(out, indent=1)); json.dump(out, open("md5-check-020.json", "w"), indent=1)
