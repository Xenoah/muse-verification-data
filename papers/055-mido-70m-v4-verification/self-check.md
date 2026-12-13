# Paper 055 self-check (separate pass, 2026-12-08)

Re-verified against raw evidence:
- 70,403,456 total elems: gguf-census-{Q4_K_M,Q8_0,f16}.json all agree; also lmeval JSON model_num_parameters=70,403,456 ✓
- Non-emb 45,237,632 = 70,403,456 − 25,165,824 (49,152×512) ✓ recomputed.
- No output.weight in tensor list ✓ (checked programmatically).
- safetensors 140,825,376 B (HF API blobs) − 140,806,912 = 18,464 ✓.
- All card arithmetic recomputed in crosscheck.log: six-avgs 42.78/41.80/40.76/40.18/36.57, five-avg 42.44,
  tokens 16.17, diffs +8.17/+2.27/+3.43/−0.35/+1.98, +2.02 over v3 chat ✓ all match draft statements.
- Eval JSON scores read directly from lmeval_main_results.json (×100, 2dp): 45.08/25.68/33.80/34.60/63.98/51.85/72.50 ✓.
  SFT six-avg 254.99/6 = 42.498 → draft says 42.50 ✓. ARC-C deviation 27.13−25.68 = 1.45; stderr from JSON 1.2766 → 1.45pt ≈1.1σ ✓ draft wording ok.
- BLiMP mean 78.81 (67 subtasks) — computed but not used in draft except implicitly; no claim made. OK.
- GGUF actual bytes from ls/stat: 49,468,192 / 76,635,424 / 142,621,984 ✓; GB conversions 0.049/0.077/0.143 ✓;
  overstatement ratios 2.0x/2.6x/1.4x — draft 第5章 says 1.4〜2.6倍 ✓.
- Bench: bench-q4km.log pp128 1337.35±48.79, tg128 216.84±15.57 ✓. Generation output in gen-greedy.log ✓ quoted exactly.
- No personal email in draft ✓ (checked). No ToS-gray automation detail ✓. Disclaimer block present ✓. 第X章 headings ✓.
- Claim-evidence balance: draft explicitly does NOT claim 42.78 is wrong, only untraceable from public artifacts ✓.

Verdict: PASS.
