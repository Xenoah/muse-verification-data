# Self-check (separate pass, 2026-12-08)
- File sizes/SHA256: re-read from sha256.txt and HF LFS in hf-api-meta.json — Q4 124,924,800 B / Q8 132,583,072 B, both hashes match. PASS
- MiB conversions: 124,924,800/2^20=119.138 → paper says 119.14 MiB. Q8 126.441 → 126.44. PASS. Decimal +4.9%: 124.92/119.14-1=4.86%, 132.58/126.44-1=4.86% → "各+4.9%". PASS
- FP32 implied: 117,640,321*4=470,561,284 B = 448.762 MiB → paper 448.76 MiB. PASS
- Reduction: 1-124,924,800/470,561,284=0.73452 → 73.45%. PASS
- Embedding share: 96,000,768/117,640,321=0.81605 → 81.61% (paper ch.1 81.6%, ch.4 81.6%). PASS
- Q4_K elems share: 3,538,944/117,640,321=3.008% → 3.0%. PASS. Q8-Q4 size diff: 132,583,072-124,924,800=7,658,272 B = 7.66 MB → paper "7.6MB". PASS (decimal MB approx)
- Probe numbers vs probe-analysis.json: Hit@1 8/8 both, AUROC 1.0 both, Pearson 0.999534, Top-1 agreement 11/12, per-doc 63.8/61.3 ms, VmHWM 277.4/280.0 MiB, load 2.55/2.52 s, tau check ans-below 1 (PDP query 2.52 Q4 / 2.89 Q8), unans-above 0. All match paper. PASS
- Abstract RAM pair: 1-550/1209=54.51% → paper 54.5%. MIRACL pair: 1-556.8/1208.7=53.94% → 53.9%. PASS
- imatrix: 356,256 B = 347.91 KiB → 347.9 KiB. PASS
- No email addresses in paper (regex check: none). Disclaimer block present, chapter format 第X章, 活用方法 chapter grounded in own measurements. PASS
Result: PASS, no corrections needed.
