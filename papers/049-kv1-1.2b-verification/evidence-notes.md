# Paper 049 evidence notes — KV1-1.2B-GGUF verification (2026-12-05 JST prep run)

Target: Xylolabs/KV1-1.2B-GGUF, commit 80b63f9ace25bb70e86ad995af0aad0c8cad2c14 (HF API sha; lastModified 2026-12-05T08:41:21Z; createdAt 2026-12-03; downloads 943 at fetch time).
Primary sources fetched verbatim at pinned commit: card-README.md (4,612 bytes), BENCHMARKS.md (2,479 bytes), SHA256SUMS, accuracy-by-size.csv (7,391 bytes), LICENSE. HF API meta: hf-api-meta.json; tree with LFS: hf-tree.json.

Claims under test (from the GGUF repo card / BENCHMARKS.md):
- C1: File-size table for 9 quants (README GB table + BENCHMARKS.md exact bytes).
- C2: Accuracy table: mean KL divergence and top-1 agreement of each quant vs the BF16 GGUF, measured with llama-perplexity --kl-divergence on 512-token chunks of WikiText-2 / chat / held-out text (exact commands published in accuracy-by-size.csv; reference build llama.cpp b12531, -ngl 99 i.e. GPU).
- C3: "Stock llama.cpp does not implement the checkpoint's 2-bit KV cache. It runs the weights using its own supported cache types." / "Requires a llama.cpp build with LFM2 support."
- C4 (base model klein-ml/KV1-1.2B, quoted by the GGUF card's premise): 2-bit KV cache (BQ2_0, 2.5 bits/value) is 6.4x smaller than fp16: 60 MiB vs 384 MiB at 32K context; 1.9 KiB vs 12 KiB per token.
- C5: License = LFM Open License v1.0, commercial use requires annual revenue under $10M.
- C6: "1.2B" parameter label.

## 1. File identity and sizes (hf-tree.json, BENCHMARKS.md, SHA256SUMS, sha256.txt)
- BENCHMARKS.md exact byte sizes vs HF tree LFS sizes: 9/9 MATCH (BF16 2,343,329,824; Q8_0 1,246,257,376; Q6_K 962,846,944; Q5_K_M 843,358,432; Q4_K_M 730,898,656; Q4_K_S 700,473,568; IQ4_XS 663,380,192; Q3_K_M 600,350,944; Q2_K 483,401,952).
- README GB table (2 decimal places, decimal GB): all 9 consistent with actual bytes (e.g. Q4_K_M 0.731 GB actual vs 0.73 GB card; BF16 2.343 vs 2.34).
- Downloaded and hashed: Q4_K_M sha256 0c0346312f12343f... == SHA256SUMS == HF LFS oid. Q8_0 sha256 e714090903e7e966... == SHA256SUMS == LFS oid. BF16 sha256 ca79b686821bccd9... == SHA256SUMS == LFS oid. NOTE: the first BF16 download silently truncated 5,309,438 bytes short (2,338,020,386 bytes, hash 8890b16b...) despite HTTP success; a range-resume completed it to the exact size and hash. All measurements below use the hash-verified files only.
- SHA256SUMS entries equal HF LFS oids for all 10 LFS files (9 GGUF + imatrix.gguf).
- imatrix.gguf: 2,342,944 bytes; card says 2.34 MB — consistent.

## 2. GGUF census (census049.py, gguf-census-q4km.json / gguf-census-q8.json)
- Q4_K_M: 148 tensors, total elements 1,170,340,608. Types: Q4_K 82 tensors, Q6_K 11, F32 55. file_type 15 (Q4_K_M).
- Q8_0: 148 tensors, total elements 1,170,340,608 (identical). Types: Q8_0 93, F32 55. file_type 7.
- HF API gguf.total = 1,170,340,608 — third-party (HF) value identical to census. llama-bench also reports model_n_params 1,170,340,608 and tensor-data model_size 728,509,440 bytes for Q4_K_M.
- "1.2B" label: actual 1.170B = 97.5% of 1.2B; the label is the base model's name (LFM2.5-1.2B), rounding up by 2.5%.
- Metadata: architecture lfm2; block_count 16; embedding 2048; head_count 32 (head dim 64); head_count_kv nonzero on only 6 of 16 layers (layers 2,5,8,10,12,14 with 8 KV heads each; other 10 layers are shortconv layers with head_count_kv 0); context_length 128,000; vocab 65,536; shortconv l_cache 3.
- Quantization provenance in metadata: quantize.imatrix.file = imatrix.gguf, dataset calibration.txt, 300 chunks / 93 entries — consistent with the card's "quantized files use imatrix.gguf".

## 3. KV-cache arithmetic (from census metadata; claim C4)
- fp16 KV per token = 6 attention layers x 8 KV heads x 64 head-dim x 2 (K and V) x 2 bytes = 12,288 bytes = 12 KiB/token. At 32,768 tokens = 402,653,184 bytes = 384 MiB. Matches klein-ml's "12 KiB per token" and "384 MiB at 32K" EXACTLY.
- BQ2_0 at 2.5 bits/value: 6 x 8 x 64 x 2 values x 2.5 bits = 15,360 bits = 1,920 bytes = 1.875 KiB/token (klein-ml rounds to 1.9 KiB). At 32,768 tokens = 62,914,560 bytes = 60 MiB. Matches "60 MiB" EXACTLY. Ratio 384/60 = 6.4x. Matches "6.4x smaller".
- So C4's arithmetic is fully consistent with the shipped GGUF metadata. The BQ2_0 runtime itself (KV1.cpp fork) was NOT run in this audit (out of scope: third-party fork build); the 60 MiB figure is a packed-cache size, and klein-ml itself notes v1 unpacks to an f16 buffer (~64 MiB at 32K) for attention, so realized peak savings are smaller — stated in limits.

## 4. Stock llama.cpp and the 2-bit cache (claim C3)
- llama.cpp b12934 (audit-046 binaries) --help: allowed --cache-type-k values are f32, f16, bf16, f8_e4m3, q8_0, q4_0, q4_1, iq4_nl, q5_0, q5_1. No 2-bit type, no bq2_0. (cachetype-help.txt)
- Direct attempt: llama-cli -ctk bq2_0 -> exit 1, "error while handling argument \"-ctk\": Unsupported cache type: bq2_0" (ct-bq2.err). C3 VERIFIED directly.
- The Q4_K_M file itself loads and runs fine in stock llama.cpp b12934 (LFM2 support present), as the card implies ("It runs the weights using its own supported cache types").
- Verbose log at -c 32768 (kv-c32768.err): llama_kv_cache lists layers 2,5,8,10,12,14 as KV layers and the other 10 as "filtered" (conv layers) — independent confirmation of the hybrid layout used in the arithmetic above. n_ctx_train = 128,000.

## 5. Speed — llama.cpp b12934, this VM (shared vCPU, ~1.5 CPU quota; no speed claim on the card, record only)
- Q4_K_M t=4: pp512 57.55 +- 1.72 tok/s; tg128 14.17 +- 0.36. t=2: pp512 68.00 +- 0.42; tg128 23.79 +- 0.40 (thread inversion under quota, same pattern as papers 043-048).
- Q8_0 t=4: pp512 33.84 +- 1.21; tg128 9.04 +- 0.17.
- Files: bench-q4km-t4.json, bench-q4km-t2.json, bench-q8-t4.json.

## 6. Peak RSS (rss.py, VmHWM sampling; Q4_K_M, llama-cli -st, temp 0)
- -c 2048, 8 tokens: peak RSS 1,244.0 MiB (sampled) / 1,243.7 MiB (rusage).
- -c 32768, 8 tokens: peak RSS 1,357.0 MiB both measures.
- Difference for +30,720 context tokens: +113.0 MiB. This is NOT the full theoretical fp16 KV (360 MiB for those tokens): in this build the KV buffer is not fully materialized for an 8-token generation (log line "CPU KV buffer size = 0.00 MiB" at init; allocation grows with use). Reported as an observation about allocation behavior, not as a refutation of the 384 MiB full-context figure, which is a capacity number for a full 32K cache.

## 7. Generation sanity (gen-heatpump.out)
- Card's own example command prompt "Explain how a heat pump works." (llama-cli -st, temp 0, seed 42, t=4, c2048, 128 tokens): fluent, correct step-by-step explanation (absorption, compression...), no loop collapse. The card's "How to run" example works as written with a current stock build.

## 8. License (claim C5)
- LICENSE file in repo is "LFM Open License v1.0", Licensor Liquid AI, Inc.; line 33 defines "Threshold" as annual revenue of $10,000,000 or more. Card statement "commercial use requires annual revenue under $10M" is consistent with the license text. VERIFIED.

## 9. KL / top-1 subset reproduction (claim C2)
Protocol (defined before running): WikiText-2 test split (Salesforce/wikitext, wikitext-2-raw-v1, parquet; 4,358 rows, 1,289,979 chars = wiki-full-test.txt). Subset = first 65,914 chars up to a newline boundary (wiki-subset.txt; llama-perplexity processed 31 chunks x 512 tokens). Used the card's own published commands (accuracy-by-size.csv) with llama-perplexity b12934, -c 512 -b 2048 -ub 512, -t 4, CPU (no -ngl): base created with the BF16 file (--kl-divergence-base; base file wiki-subset.kld, 1,036,250,908 bytes), then BF16 (self-check), Q4_K_M and Q8_0 evaluated against it (--kl-divergence). Files: kl-base.out/.err, kl-BF16.out/.err, kl-Q4_K_M.out/.err, kl-Q8_0.out/.err.
Results (Mean KLD / Same top p, llama-perplexity final statistics):
- BF16 self-check: KLD 0.000000 +- 0.000000; top-1 100.000 +- 0.000%. (Card's BF16 row: 0.000045 / 99.598% — nonzero because their base was produced under different conditions than the evaluating run; under identical build/conditions the self-comparison is exactly 0/100%, confirming the card's BF16 row is a measurement floor, not model behavior.)
- Q4_K_M: KLD 0.034689 +- 0.000577; top-1 89.652 +- 0.343%. Card full-set: 0.032203 / 90.147%. Subset KL is +7.7% relative, top-1 -0.50 pt vs the full-set values.
- Q8_0: KLD 0.000841 +- 0.000013; top-1 98.242 +- 0.148%. Card full-set: 0.000844 / 98.402%. KL matches to -0.4% relative; top-1 -0.16 pt.
- BF16 PPL on the subset (base run): 16.9883 +- 0.57294 (final estimate); eval runs report Mean PPL(base) 16.969414 (chunk-averaged statistic; the two figures are different aggregations of the same run family — the paper cites the KL statistics, which are the claim under test).
Verdict on C2: on a 31-chunk subset, both tested quants reproduce the card's full-set KL/top-1 in direction and magnitude; Q8_0 is essentially exact. The remaining 7 quants and the chat/held-out datasets were not reproduced (held-out/chat texts are not published).

## 10. Prior-research / independent verification check (web search, 2026-12-05)
- Search "KV1-1.2B klein-ml 2-bit KV cache independent benchmark verification": hits were the klein-ml card itself, Klein's own blog, a Smart Chunks article that explicitly flags the base-model figures as "All figures are self-reported", and an HF//RADAR auto-summary (which supplies the 1,170,340,608 parameter count used as a cross-check above). No independent measured reproduction of the GGUF repo's size/KL table was found.
- Note: BENCHMARKS.md also lists klein-ml's own GGUF rows: their Q4_K_M differs from Xylolabs' by 384 bytes (730,899,040 vs 730,898,656) with a different sha256 and worse KL (0.049120 vs 0.032203) — consistent with the card's claim that Xylolabs used its own imatrix; the KL difference itself is part of claim C2 tested above.
