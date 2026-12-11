# Paper 041 evidence notes — LinnetTTS (VoxRT) claim verification
Date: 2026-12-02 (JST). Environment: shared vCPU VM, AMD EPYC 9D25, 4 vCPU visible (1.5 shared cores), Linux x86-64, Python 3.12.3.

## Primary sources
- GitHub repo VoxRT/LinnetTTS, HEAD f7a59bc (v0.2.1), cloned 2026-12-02. README.md, docs/model-card.md, docs/benchmarks.md.
- Weights release weights-v1 (GitHub Release): linnet-en-35m-weights-v1.tar.gz (230,018,407 bytes downloaded).
  sha256sum -c SHA256SUMS: ALL OK (fp16, fp32, tokenizer, both voices, LICENSE, NOTICE, model-card).
- MANIFEST.json (in release): parameters 41,425,219; tensors 223; reference_md5 b642e8aa7bbb37bfbd844da7ec38a72b
  (text "The quick brown fox jumps over the lazy dog.", f1 voice, seed 0, temp 0.3, cfg 2.0, threads 1, runtime 0.2.0, 61,440 samples).
- Vendor secondary: Medium posts by VoxRT (2026-11). Independent third parties (tokenstrom, llms.blog) only relay vendor
  numbers; NO independent reproduction of params/speed found (prior-research check, 2026-12-02, 2 queries).
  Note: older third-party posts describe a non-open weights license; current repo HEAD (PR #5 merged) states Apache-2.0
  for weights/tokenizer/voices. License change itself is documented in git log (561b7ea, deb90eb).

## Claims and results
1. Total params 41.4M (LM 31.5M incl. text table 3.1M; decoder 9.9M); model name "35m" is a label, not a count.
   CENSUS (own parser, safetensors headers, both files): total 41,425,219 (fp32 and fp16 identical counts, 223 tensors);
   lm.* = 31,523,521; decoder.* = 9,901,698; lm.text_embed.weight = [6001, 512] = 3,072,512;
   total minus text table = 38,352,707 (README: 38.4M). All match rounded claims AND the MANIFEST exact count.
   Nuance: lm_config vocab_size=6000 / card "6000 pieces" vs text table 6001 rows (+1 row) — README itself says 6001x512.
2. fp16 weights file 83,075,620 bytes exactly. MATCH (stat + MANIFEST + SHA256 OK). fp32 file 165,722,852 B (~166MB claim).
   Tokenizer 102,075 B. Voices: both [76, 48] float32 (card: 76x48, ~6 s prompt).
3. Speed (vendor's own bench script tools/bench_cpu_tts.py, same 3 texts 44/99/321 chars, warm-up + median of 3):
   - 1 thread: RTF 14.57% / 14.48% / 15.04% (vendor i9-13900K: 10.6% total). Peak RSS 185.2 MB (vendor table: 187 MB).
   - 4 threads: RTF 23.18% / 18.86% / 20.94% — SLOWER than 1 thread on this shared vCPU VM (vendor i9: 3.4%).
   - Streaming per-step (own bench041.py, 5 reps, 44-char text): 1 thread median step 10.54 ms (RTF_step 13.2%;
     vendor i9 7.0-7.4 ms / 9%); 4 threads median step 4.82 ms but mean 14.30 ms (huge variance, contention spikes),
     so sentence-level RTF still degrades at 4 threads.
   - Prime with prepared voice (44 chars): 1 thread median 32.5 ms, first audio 42.8 ms (vendor i9: prime 14 ms, first 22 ms).
     4 threads: prime 18.2 ms, first audio 23.8 ms.
   All runs still faster than real time (RTF < 25%) on a weak shared CPU — the real-time claim holds here with margin,
   but the thread-scaling direction reverses vs the vendor desktop.
4. Reference MD5: sample count EXACT (61,440 = 2.56 s). MD5 does NOT reproduce on this x86-64 machine:
   manual 44-byte-header WAV exactly per synth.rs (clamp, *32767, round) gives 57f948ad6a472273324cbf4b179f37af
   with BOTH wheel 0.2.1 and wheel 0.2.0 (identical to each other) != b642e8aa7bbb37bfbd844da7ec38a72b.
   => Version difference excluded; cause is CPU/numeric-path difference (AMD EPYC here vs reference machine).
   README frames the MD5 as "reproduced only by x86-64 builds; use it as a check there" — on this x86-64 build it fails,
   so the MD5 check is not portable across x86-64 CPUs. Vendor's own caveat (cross-arch drift <2e-3, fp16 trajectory
   amplification in model card) explains the mechanism but the check as stated over-promises.
5. Bit-identity across thread counts (README/model card claim): CONFIRMED exactly — synthesize t1 vs t4 arrays equal
   (max abs diff 0.0), repeat runs identical, streaming concatenation == synthesize output exactly.
   Chunk contract CONFIRMED: first chunk 1,200 samples (=1920-720), middle 1,920, last chunk 720 samples all zero;
   33 steps for the 44-char text; sample_rate 24,000; samples_per_step 1,920; output_delay 720.
6. Peak memory: Python-process peak RSS 185.2 MB (t1) / 185.1 MB (t4) vs README "about 160 MB on Linux" (native runtime
   context) and vendor bench table 187 MB (Python process). Our figure matches the like-for-like Python figure.
7. Pi Zero 2 W 75% RTF / first-audio phone figures: NOT measured (no hardware). Quality/WER: NOT measured
   (vendor bench also measures speed only). Training-data hours: not verifiable from released files (out of scope).

## Files
census041.py / census-results.json; bench-t1.json / bench-t4.json (vendor script output); bench041.py / bench-results.json;
md5check.py / md5-check.json; md5check020.py / md5-check-020.json; local/ (weights, verified); weights.tar.gz.
