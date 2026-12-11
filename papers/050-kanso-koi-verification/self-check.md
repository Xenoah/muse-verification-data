# Self-check — Paper 050 (separate pass, 2026-12-06)

Re-verified against raw evidence in audit-050/:
- File sizes: hf-tree.json LFS sizes / 1e9 = 1.282439008 / 1.471805280 / 1.673006944 / 2.165038944 / 4.069678944 → card 1.28/1.47/1.67/2.17/4.07 all match at 2dp. OK
- SHA-256 Q4_K_M 535dc4bf…f04ec == card checksum == HF LFS oid (download log + sha256sum output). OK
- Census: total 2,031,739,904 (gguf-census-q4km.json) == HF gguf.total == llama-bench model_n_params. token_embd 311,164,928; output.weight separate 311,164,928; body 1,409,410,048; tied counting 1,720,574,976. Derived: +19.5% vs 1.7B (recomputed: 19.5), +1.2% tied (recomputed: 1.2). OK
- Context: metadata qwen3.context_length 40,960 (census) vs card 32,768. KV arithmetic recomputed: 28*8*128*2*2 = 114,688 B = 112 KiB/token; x1024 = 112 MiB; x32768 = 3.5 GiB; x40960 = 4.375 GiB. OK
- Acceptance: acceptance-extracted.json — 7/7 exact vs card (ex1-ex7), ex8 == card limitation statement, ex9 invented text == card warning. Extraction was mechanical (regex on raw llama-cli -st logs). OK
- Bench: t4 pp512 37.68±2.49 / tg128 8.53±0.55; t2 pp512 47.54±1.27 / tg128 14.91±0.25 (bench JSONs). Ratio 14.907451/94 = 15.9% recomputed. OK
- RSS: rss-c1024.err json: sampled 2,062.9 MiB / rusage 2,062.5 MiB → paper says "約2,063MiB". OK
- Category sum: 72+94+43+62+105+64+60 = 500 recomputed. OK
- MLX merge warning: mlx-card-README.md lines 49-52 verbatim ("Do NOT merge the adapter into the weights: fusing measurably damages behavior (money ITN and filler deletion)"). GGUF conversion step 1 (card-README.md Model Conversion): merged in FP32. OK
- No personal email/address in paper, evidence, or figures (the only address-like string is the card's fictional example "anna at example dot com" / example.com). Disclaimer block present; chapters use 第X章 form. OK
- Figures: fig1-params-and-sizes.png built only from this audit's own census/size data. 資料図 2 diagrams checked visually (see diagram-check-record.md in illustrations/2026-12-06-050/).

Verdict: PASS (self fact-check).
