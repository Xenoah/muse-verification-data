# Self-check — Paper 051 (separate pass, 2026-12-06)

Re-verified against raw evidence in audit-051/:
- SHA-256: all 3 GGUFs == HF LFS oids in hf-tree.json (sha256.txt vs tree: e90ec3c5… / fd4e6024… / 8e997b6b…, all match). Steered target b5089ad8… == hf-tree-1b.json LFS oid. OK
- Sizes: bytes -> MiB = 230.38 / 241.39 / 278.04 (card 230.4 / 241.4 / 278.0, match at 1dp as MiB); decimal MB = 241.6 / 253.1 / 291.5 (+4.86% each, paper says +4.9%). Total 786,235,552 B recomputed. OK
- Census: total 268,098,176 in all 3 (gguf-census-*.json) == HF gguf.total; -0.70% vs 270M recomputed. Vocab 262,144 from token_embd dims [640, 262144]; Akal-1B [1152, 262144] from audit-048 census. OK
- Bench (bench-*.json, 3 reps): t4 Q4_0 tg 30.78±4.13 / Q4_K_M 30.40±4.16; t2 54.24±3.77 / 47.61±2.72. Ratios recomputed: card 96.65/57.01 = 1.6953 (+69.5%); ours t2 +13.9%, t4 +1.3% (paper rounds t4 to +1.3% from 1.25%). OK
- RSS: rss-q4km-c2048.err json sampled 357,248 KiB = 348.9 MiB = 365.9 MB; (348.9/328.6-1) = +6.2% recomputed. KV arithmetic CORRECTED during this check: 18 layers x 1 kv-head x 256 dim x K/V x 2 B = 18,432 B = 18 KiB/token; x2048 = 36 MiB (paper originally said 36 KiB/72 MiB — fixed in paper and evidence-notes). Payload 246,587,904 B = 235.1 MiB. OK after fix
- PPL (ppl-*.err): Q8_0 34.8568 / Q4_K_M 38.0905 / Q4_0 40.4057. Gaps recomputed: card (36.78/28.47-1) = +29.2%; ours (40.4057/38.0905-1) = +6.1%. OK
- Speculative: spec-q4_0.out Generation 7.7 t/s vs spec-baseline.out 9.0 t/s -> -14.4% (paper says -14%). Card ratios recomputed: 29.23/23.88 = 1.2241; 30.67/22.08 = 1.3890; 32.06/26.53 = 1.2084. OK. Acceptance rate: no counter in either log — stated as unmeasured. OK
- imatrix: 945,856 B (hf-tree.json) vs card "175 KB" -> ratio 5.40x (paper says 約5.4倍). OK
- No personal email in paper, evidence-notes, or figure (checked: no personal mail address string in paper). Disclaimer block present; chapters use 第X章 form; title is the registered 2-tier form. Paper length 7,377 chars (final, after review fixes) (within 6,000-8,000 target).
- Figure fig1-card-vs-measured.png built only from this audit's own card-vs-measured data; visually checked (labels, values 328.6/348.9, tg bars match bench/card values).

Verdict: PASS (self fact-check), after the KV arithmetic fix above.
