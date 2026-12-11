# Self-check — Paper 052 (separate pass, 2026-12-07)
All derived values recomputed from raw evidence and matched the draft:
- embedding share 167,772,160/268,098,176 = 62.58% ✓; Q4_K_M/F16 = 0.4742 ✓
- Q2_K payload bpw = 230,552,064*8/268,098,176 = 6.8796 ✓ (file-level 7.32, draft states payload basis)
- Q2_K vs Q4_K_M size diff 6.14% ✓; Q4_K_M 249.21 MiB / 261.3 MB ✓
- emb_q4_0 tg ratio 52.11/34.23 = 1.522 ✓; Q2_K t4 tg ratio 1.0055 ✓; RSS 483,672 KiB = 472.3 MiB ✓
- F1 recomputation from quantisation-results.json P/R: all 9 within 0.06 of recorded F1 ✓
- docs/s range: 7.32 clearly out; 8.19 rounds to 8.2 (in range at card's precision) -> draft's "8 of 9" stands
- Probe totals: planted items 4+7+4+2 = 17 ✓; labels found match probe-results.json; IP mislabel (CARD_CVV) confirmed in raw output
- Q2_K tensor census: zero Q2_K types {F32 109, Q8_0 1, Q4_0 72, Q3_K 36, Q5_0 18} ✓ from gguf-census json
- No email addresses in draft (grep @ count 0 in paper; card of GGUF repo contains none)
- Disclaimer block present; chapter headings use 第X章 form; 活用方法 chapter grounded only in this run's measurements
PASS
