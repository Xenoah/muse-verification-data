# Paper 036 evidence notes — Gemma 3 270M claim verification (2026-11-29)

## Claims (primary sources)
1. Google Developers Blog "Introducing Gemma 3 270M" (2025-08-14, developers.googleblog.com): total 270M params = 170M embedding (vocab 256k) + 100M transformer blocks. INT4-quantized model used 0.75% of a Pixel 9 Pro battery for 25 conversations (internal tests, conversation length unspecified). QAT checkpoints enable INT4 with minimal degradation.
2. HF model card google/gemma-3-270m-it: context 32K tokens for 270M (128K is for 4B+); trained on 6T tokens; IT benchmark table: IFEval 51.2 (0-shot), HellaSwag 37.7, PIQA 66.2, ARC-c 28.2, WinoGrande 52.3, BBH 26.7. Decoding/sampling conditions for IFEval are NOT stated on the card.
3. Distribution used here: ggml-org/gemma-3-270m-it-GGUF (llama.cpp org), Q8_0 file only: 291,545,600 bytes, SHA256 (HF LFS) 0ef57d2c838458a1952664260dcba38e5bdda37494f3af732f06e4add24068e3.

## Prior independent work (searched 2026-11-29)
- 50gramx network: IQ2_M build measured 34.6–69.0 tok/s on 2 unnamed machines, 0.2 GiB resident; needle recall failed at 4K context in their probe.
- localmaxxing community leaderboard: assorted speed runs, no controlled conditions.
- Wccftech stunt coverage: Gemma 3 270M run on an office printer with 14MB RAM (engineered demo, not a benchmark).
- No independent IFEval re-measurement of the 270M IT model found. Uniqueness of this paper: GGUF tensor-level split of the 170M/100M claim + official-checker IFEval subset + speed/RSS on a weak shared vCPU, all in one reproducible record.

## Environment
- VM: AMD EPYC 9D25, 4 vCPU visible, effective ~1.5 shared vCPU, MemTotal ~7.9 GB.
- Runtime: llama.cpp b12818 release binaries (reused from paper 034 set, audit-034/llama-b12818/).

## Planned measurements
- File integrity: size + SHA256 vs HF LFS oid.
- GGUF metadata: total tensor elements; token_embd elements (= vocab x 640) vs all other tensors, to test the 170M/100M split; context_length vs card 32K.
- llama-bench pp512/tg128, threads 1/2/4, reps 3 (Q8_0).
- Peak RSS via llama-cli at ctx 4096 and ctx 32768 (card context).
- IFEval: official google-research checker, first 60 prompts (same subset convention as paper 034), llama-server, greedy decoding (temperature 0) — chosen for reproducibility because the card does not disclose decoding conditions; max_tokens 1024. NOT head-to-head comparable with vendor 51.2 (subset, Q8_0 GGUF vs presumably BF16 original, decoding differs); report strict/loose prompt- and instruction-level.
- NOT verified: battery 0.75% claim (no Pixel 9 Pro; conversation length undefined by vendor), full 541-question IFEval, other card benchmarks, QAT INT4 quality (the QAT GGUF was not used; Q8_0 used instead — stated as a limitation).

## Results (2026-11-29, this run)
- File integrity VERIFIED: size 291,545,600 B = HF API size; SHA256 0ef57d2c838458a1952664260dcba38e5bdda37494f3af732f06e4add24068e3 = HF LFS oid exactly (gguf.sha256.txt).
- GGUF split (gguf-split.json, gguf-tensors.json; gguf-py reader): total elements 268,098,176 (236 tensors). token_embd.weight shape [640, 262144] = 167,772,160 elements; NO separate output tensor (embeddings tied; only output_norm [640]). Non-embedding = 100,326,016.
  - Blog claim "170M embedding + 100M transformer = 270M": actual 167.8M / 100.3M / 268.1M — all within rounding (emb -1.3%, transformer +0.3%, total -0.7%). Claim SUBSTANTIATED as rounded figures. Embedding share = 62.6% of all parameters.
  - Vocab: 262,144 exactly (=256K in binary units) ✓. context_length 32,768 ✓ matches card 32K (no discrepancy, unlike papers 034/035). block_count 18, embedding_length 640.
- Speed (bench-results.json; llama-bench -p 512 -n 128 -r 3, Q8_0): pp512 t1 200.52±25.52 / t2 218.19±29.19 / t4 200.25±11.01 tok/s. tg128 t1 40.97±8.88 / t2 36.54±5.59 / t4 24.46±0.75 tok/s. Decode is FASTEST at 1 thread and slowest at 4 — thread reversal on shared vCPU, same pattern as papers 033/034.
- Peak RSS (rss036.py, llama-cli, t2): short prompt ctx 4096 → 378.4 MB; short prompt ctx 32768 → 463.3 MB. GPT review round 1 correctly flagged that short-prompt RSS may understate the filled-context state, so a re-measurement was run with a 29,383-token prompt filling the 32,768 context (prompt eval 222 s): peak RSS 480.2 MB (rss-ctx32768-full.json) — only +16.9 MB over the short-prompt value, consistent with sliding-window attention (512) on most layers keeping KV growth small. Conclusion (~0.5 GB at full context) stands on the corrected method.
- IFEval collection incident (transparency): the first collection process was still running when a server process was stopped for an interim scoring attempt; the two writers interleaved and the resulting file (71 lines, some empty/error rows) was judged unreliable and discarded (kept as ifeval-responses-corrupted.jsonl / ifeval-results-corrupted.json). The subset was then re-collected in a single clean run with one writer; only the clean run's results are reported.
- IFEval subset (ifeval-results.json, ifeval-responses.jsonl; official google-research checker; first 60 prompts / 93 instructions — same subset convention as paper 034; llama-server t2 ctx 4096, greedy temp 0, max_tokens 1024; 3/60 responses hit the cap; total completion tokens 11,308; collection took two batches under identical settings after the first collection process ended at 46/60 without an error log):
  - strict prompt-level 33.33% (20/60), strict instruction-level 38.71% (36/93); loose prompt 35.00%, loose inst 39.78%.
  - Vendor card figure: 51.2 (full 541 prompts, model precision and decoding undisclosed). Our strict instruction-level is 75.6% of that figure; NOT a head-to-head falsification (subset composition, Q8_0 vs presumably BF16, greedy vs undisclosed decoding).
  - Zero-score types (strict): combination:repeat_prompt 0/4, combination:two_responses 0/3, change_case:english_capital 0/3, keywords:frequency 0/6, keywords:letter_frequency 0/5, language:response_language 0/3, length_constraints:number_paragraphs 0/3, detectable_content:number_placeholders 0/1.
  - Perfect types: detectable_format:title 3/3, change_case:capital_word_frequency 2/2. Strong: json_format 5/6, no_comma 5/7.
  - Cross-paper reference (same first-60 subset, paper 034): LFM2.5-350M strict instruction-level was 79.57% — about 2.06x this model's 38.71% on the identical prompt subset (decoding differed: 034 used temp 0.1/top_k 50/rep 1.05 per that card's recommendation; 036 used greedy because the Gemma card discloses no decoding conditions).

## Not verified
- Battery claim 0.75% / 25 conversations (no Pixel 9 Pro; vendor does not define conversation length).
- Full 541-question IFEval; other card benchmarks (HellaSwag/PIQA/ARC/WinoGrande/BBH).
- QAT INT4 checkpoint quality/speed (Q8_0 GGUF used; the official QAT GGUF was not the file measured).
- 6T training tokens and other training-side claims (not observable from the artifact).
