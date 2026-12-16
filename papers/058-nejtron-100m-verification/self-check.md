# Paper 058 self-check (separate pass, 2026-12-10)
Recomputed from raw evidence files (self-check-recompute.txt):
- Census total 105,404,160 for all 7 downloaded GGUFs — matches draft 4.1.
- Size table mismatches: 0/30 — matches draft 4.2. BPW mismatches: exactly the 5 listed (Q5_1 6.054, Q4_0 4.652, IQ3_XS 3.463, IQ2_XS 2.553, IQ1_S 1.957) — matches draft.
- PPL logs re-grepped: sep-file F16 9.0025 / IQ1_S 14.5552 / Q1_0 5860.2385; nosep80 F16 6.7027; stories3 Q8_0 5.5331, IQ1_S 8.7754, Q1_0 5397.3533, Q4_K_M 5.5789, deperm 150.7099, own-F32 5.5203 — all match draft.
- Loss conversions: ln(5.5203)=1.7084, ln(6.7027)=1.9025 (draft corrected from 1.7085/1.9020 after this check); gaps +0.512 / +0.620 match.
- Gen metrics re-read from gen-analysis.json: Q1_0 greedy top-share 1.000, run 200, distinct 0.005; sampled run 142 — match draft 4.5.
- Arithmetic: 256,347*8,192=2,099,994,624; /105,404,160=19.92; exp(1.004)=2.729; safetensors 421.63MB — match draft 4.4.
- Bench values re-read from bench JSONs — match draft 4.7.
- No email-address patterns in draft (checked visually; target cards contain no personal email in quoted material — developer email in Akal cards was a different paper; Nejtron cards list no email).
- Disclaimer block present; chapter headings use 第X章 form; "活用方法" chapter ties every item to a measured result in this paper.
Result: PASS (with the two rounding corrections above applied).
