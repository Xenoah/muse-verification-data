# Paper 045 evidence notes — MiniCPM5-2B-GGUF claim verification

## Target
- Repo: saidutta69/MiniCPM5-2B-GGUF (HF), commit sha 677ad19c14767987548c15374c8322a01443bbf1, lastModified 2026-09-20
- Primary source: card-README.md (7,671 bytes, saved from HF raw at pinned commit)
- Base model: openbmb/MiniCPM5-2B

## Claims on the card (verbatim categories)
1. File sizes (decimal GB): Q8_0 2.68 / Q6_K 2.07 / Q5_K_M 1.81 / Q4_K_M 1.56 / IQ4_XS 1.42; imatrix 3 MB
2. Headline speed (Tesla T4, llama.cpp b10709, -ngl 99): Q4_K_M gen 102.6 tok/s, IQ4_XS 114.5 tok/s; "100+ tok/s on a T4"
3. VRAM ctx8192 full offload: Q4_K_M 1,861 MiB; all quants <3 GB
4. PPL (card, WikiText-2 test subset 200KB, ctx512, llama-perplexity CPU): F16 15.16; Q4_K_M 15.65 (+0.49)
5. PPL (independent check in card, WikiText-2 raw test 1.29MB, ctx512): Q8_0 14.16; Q4_K_M 14.58 (+0.42 vs Q8_0)
6. Architecture: 42 layers, GQA 16Q/2KV, context 131,072 (GGUF metadata llama.context_length)
7. Behaviour spot checks (Q4_K_M): GSM8K-style arithmetic correct (29); is_prime correct with edge guards; Chinese: exactly 3 fluent sentences about photosynthesis; native tool calling get_weather{city:Paris} + calculate{expr:237*419} both correct; reasoning traces "[Start thinking]...[End thinking]"
8. License: Apache 2.0 inherited from base

## Prior-work check (2026-12-04, browser search, 4 queries EN)
- No independent verification of THIS repo's specific claims (sizes / its PPL table / T4 numbers) found in limited search.
- Other quantizers of the same base exist with their own fidelity data on different corpora/profiles (ngquocvinh: KLD/Top-1 vs BF16 on 16+16 chunks ctx4096, BF16 PPL 11.7502 pilot; bartowski via Spectral Compass: PPL 15.903 Q4_K_M held-out wikitext-2). Different files and different protocols — not a reproduction of this card.
- Upstream total parameters 2,516,756,480 (non-embedding 1,981,982,720) are documented by OpenBMB's own card — so the "2B" name refers to the non-embedding scale, a naming nuance to state precisely.
- Uniqueness of this paper: full tensor census of the actual GGUF file, SHA256 vs HF LFS, PPL reproduction under both of the card's stated protocols, CPU RSS/speed on a weak shared vCPU VM, and re-running the card's own behaviour spot checks.

## HF API metadata (hf-api-blobs.json, pinned)
- gguf.total (HF) = 2,516,756,480 elements; architecture llama; context_length 131072
- LFS sizes: Q8_0 2,679,712,704 / Q6_K 2,070,227,904 / Q5_K_M 1,808,063,712 / Q4_K_M 1,561,320,672 / IQ4_XS 1,423,510,752 / imatrix 3,141,824
  -> all match card GB values at decimal-GB rounding (2.68/2.07/1.81/1.56/1.42 GB; imatrix 3.14 MB ~ "3 MB")
- Q4_K_M LFS SHA256: cd67893878fc01868511b46549f72bd03ef34a5cedb4fd156e4d725521a64b83

## Local corpus
- wikitext-test.txt: 1,292,013 bytes from Salesforce/wikitext wikitext-2-raw-v1 test parquet (4358 rows joined by \n) — matches card's "1.29 MB" raw test size.
- wikitext-test-200k.txt: first 200,000 bytes of the same file (card's subset protocol; exact subset boundaries not specified on the card — limitation to state).

## Measurements (llama.cpp b12818, AMD EPYC 9D25 shared vCPU VM, 4 vCPU / ~7.9GB RAM)
- Download: Q4_K_M 1,561,320,672 bytes; SHA256 cd67893878fc01868511b46549f72bd03ef34a5cedb4fd156e4d725521a64b83 == HF LFS value exactly (first transfer closed 3,922,791 bytes short; resumed with curl -C - and then matched).
- Census (census045.py, gguf-census.json): 381 tensors, total 2,516,756,480 elements == HF gguf.total == upstream total. token_embd 267,386,880 (Q4_K) + output 267,386,880 (Q6_K, untied); total minus both = 1,981,982,720 == upstream "non-embedding" figure exactly. Metadata: block_count 42, head_count 16 / kv 2, context_length 131072, embedding 2048, FFN 6144, vocab 130,560, license apache-2.0, languages [en, zh], sampling temp 1.0 / top_p 0.95 embedded. Tensor types: Q4_K 253 tensors / 1,973,944,320 elems; Q6_K 43 / 542,638,080; F32 85 / 174,080.
- imatrix metadata in file: quantize.imatrix.chunks_count=100, dataset wiki.train.raw, entries 294 — matches card's "100 chunks of WikiText-2 train" statement.
- Bench (llama-bench -p 512 -n 128 -r 3): t1 pp 23.78 / tg 9.38; t2 pp 34.16 / tg 11.23 (fastest); t4 pp 28.13 / tg 6.06 (4 threads slowest — reverse scaling on shared vCPU). Best CPU tg 11.23 tok/s = 10.9% of the card's T4 figure 102.6 (different hardware; not a refutation of the T4 number itself).
- RSS (llama-server, VmHWM): ctx 8192 peak 2,370.9 MiB (card's GPU VRAM figure for Q4_K_M is 1,861 MiB; CPU RSS is +509.9 MiB / +27.4% — different quantity, runtime+KV included).
- ctx 131072 default (f16 KV): OOM-killed during load, never reached "listening"; peak RSS 5,514.4 MiB (rss-server-131072.log, rss.json).
- ctx 131072 with -ctk q8_0 -ctv q8_0: loaded and reached "listening" (rss-server-131072-q8kv.log); observed RSS snapshot ~5,003,232 KB (~4.77 GiB) while running.
- PPL protocol A: llama-perplexity (b12818, c512/b512, t2) on wikitext-test-200k.txt (first 200,000 bytes): Final estimate PPL = 15.6429 +/- 0.31198 (89 chunks, 45,568 tokens) vs card 15.65 -> diff -0.007. Protocol B (full 1.29MB) not run — time constraint, stated as limitation.
- Probes (probes.json, llama-server c8192 t4, temp 0, seed 42, max 1024 tokens, reasoning-budget 512): P1 arithmetic content "29" correct; P2 is_prime finish=length at 1024 tokens, reasoning leaked into content, code truncated before final return True (design logic itself sound); P3 Chinese exactly 3 sentences (3x 。); P4 tool calls both correct (get_weather{city:Paris}, calculate{expr:237*419}, typed IDs, finish_reason tool_calls); P5 one sentence. "[Start thinking]" literal: 0 occurrences in probes.json and server.log.
- ChatGPT gate: round1 8/10 公開可, round2 8/10 公開可, no major errors -> converged (gpt-review-record.md). Self-check PASS (self-check.md).
