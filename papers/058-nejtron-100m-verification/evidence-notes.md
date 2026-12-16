# Paper 058 evidence notes — Nejtron-100M-Base-GGUF verification
Date: 2026-12-10 (JST). Target: Jadro-ML/Nejtron-100M-Base-GGUF @ 8c6fb85138cefd5ba53278c8dcda12be63ee7079 (created 2026-12-09T19:57:33Z), base Jadro-ML/Nejtron-100M-Base.
Env: AMD EPYC 9D25 shared vCPU (4 threads used), Linux 7.0.0-56-generic, llama.cpp build 12934 (commit 3fcb10c06, audit-046 binaries), transformers 5.27.0 + torch 2.15.0+cpu + sentencepiece (venv).

## Prior-work check
EN/JA web searches (2026-12-10): no independent verification of Nejtron-100M found; only author's HF pages and a NeyroLearn news item about the 25M sibling. 

## Census (census057.py parser, gguf-census-*.json)
- All 7 downloaded GGUFs (F16/Q8_0/Q4_K_M/IQ2_XXS/IQ1_M/IQ1_S/Q1_0): 128 tensors, total elements 105,404,160 = 105.4M claim EXACT. llama-bench model_n_params also 105,404,160; transformers sum(p.numel()) also 105,404,160.
- Metadata: llama arch, block_count 14, embedding 768, heads 12 (KV 12), FFN 2048, ctx 512, vocab 8192, rope theta 10000, rms eps 1e-6 — all match base card + config.json (tie_word_embeddings true; GGUF has no separate output.weight, only output_norm).
- add_bos_token=false, add_eos_token=false, eos id 3, bos id 1 (gguf-py read).

## Sizes / SHA (hf-meta-blobs.json, sha256-downloaded.txt)
- Card size column: 30/30 match HF LFS sizes at decimal MB (1e6), 1 decimal rounding.
- 7 downloaded files: byte size == LFS size and SHA256 == LFS sha256 for all 7.
- Base safetensors: 421,630,840 B = 421.6 MB vs card "422 MB" OK.

## Bits-per-weight (recompute = LFS bytes*8/105,404,160)
- 25/30 match card at 1dp rounding. 5 mismatches, all card 0.1 BELOW recomputed rounded value: Q5_1 6.0 vs 6.054, Q4_0 4.6 vs 4.652, IQ3_XS 3.4 vs 3.463, IQ2_XS 2.5 vs 2.553, IQ1_S 1.9 vs 1.957. No single alternative denominator reproduces 30/30 (106.0M -> 28/30; truncation of exact -> 21/30). Mechanism not identified; deviation max 0.057 bpw.

## Token-table precision claim
- token_embd = 6,291,456 elements = 5.97% of total. Stored types: F16 file: F16; Q1_0 file: Q6_K (payload approx 5,160,960 B = 26.6% of the 19,384,704 B file); IQ1_S/IQ1_M/IQ2_XXS: Q5_K (approx 4,325,376 B = 16.8% of IQ1_S file); Q4_K_M: Q6_K. Claim "kept at higher precision in all" verified for the 7 downloaded files.

## Training arithmetic (base card)
- 256,347 steps * 16 * 512 = 2,099,994,624 tokens ≈ 2.1B OK; /105.4M = 19.92 ≈ "about 20 tokens per parameter" OK; warmup 2,563 = 1.00% of steps; exp(1.004) = 2.729 ≈ "perplexity 2.7" OK; 2.1B/532M = 3.95 ≈ "about 4 passes" OK.

## Validation loss reproduction (transformers, author's code path, eval_original.py)
Sample: first 80 complete stories of TinyStoriesV2-GPT4-valid.txt (range-downloaded head 2,000,001 B; 2,467 complete stories in head).
- validation per-story+EOS loss 0.9624 (PPL 2.6179, 15,980 tok); packed-with-EOS 512-block loss 1.0241 (PPL 2.7846, 15,841 tok). Card claim 1.004 lies between the two protocols.
- 3-story subset (stories3.txt): per-story+EOS loss 1.0026 (PPL 2.7254) — near-exact match to 1.004.
- train sample (80 stories, train head): per-story 0.8623, packed 0.9082 — train < validation by ~0.10-0.12 nats.

## llama.cpp perplexity (llama-perplexity b12934, -c 512, -t 4)
- stories3.txt (1,137 sp tokens, newline-joined, no literal separators): HF packed loss 1.1966 (PPL 3.3088) vs llama F16 PPL 5.5203 (loss 1.7085). Gap +0.512.
- valid-nosep.txt (80 stories, 15,980 sp tokens): HF packed loss 1.2822 (PPL 3.6045) vs llama F16 PPL 6.7027 (loss 1.9020). Gap +0.620.
- Quant ladder, stories3, llama.cpp: F16 5.5203 / Q8_0 5.5331 / Q4_K_M 5.5789 / IQ1_S 8.7754 / Q1_0 5397.3533.
- Q4_K_M on valid-nosep: PPL 6.8171 (vs F16 6.7027).
- PITFALL: feeding the raw sample WITH literal "<|endoftext|>" strings gives F16 PPL 9.0025 / IQ1_S 14.5552 / Q1_0 5860.2385 — llama.cpp tokenizes the literal separator as ~10 ordinary tokens (33 chunks vs 32), inflating loss. Not used for cross-runtime claims; quant ordering on that file is consistent with stories3.

## Controls for the runtime gap
- Tokenizer: llama-tokenize (b12818) IDs == SentencePiece IDs on story sample ([332, 865, 8170, ...] 60 tokens) and prompt "Once upon a time" [439, 447, 268, 410]. Identical.
- Weights: safetensors vs F16 GGUF — token_embd/ffn_down/attn_v/attn_output/output_norm match at fp16 rounding (max |diff| <= 2.4e-4). attn_q/attn_k differ as-is but match EXACTLY (max 2.4e-4) after the standard llama.cpp interleave permutation within each 64-dim head (compare4.py, layers 0/5/13, q and k).
- De-permuted GGUF (in-place row rewrite, 28 tensors): llama PPL explodes to 150.7099 and greedy story changes — shipped permutation is the correct pairing for llama.cpp.
- Own reconversion (research-002 convert_hf_to_gguf.py, F32, from the released safetensors): llama PPL = 5.5203, identical to shipped F16 → no fp16 penalty, no author conversion error detectable.
- Greedy generation "Once upon a time": transformers original and llama.cpp F16 produce the IDENTICAL 200-token story (Lily/mint), both self-terminating at EOS. Fragment prompt: both emit EOS immediately.
- Cause of the +0.5-0.6 nat llama.cpp-vs-transformers gap: NOT isolated in this run (limitation).

## Generation claims (llama-completion b12934, prompt "Once upon a time", n=200, seed 42)
Greedy (temp 0) and sampled (temp 0.8, top-k 50, base-card settings). Metrics in gen-analysis.json.
- Q1_0 greedy: output is prompt tail + "time" x200 — top-word share 1.000, max same-word run 200, distinct ratio 0.005. Sampled: degenerates, "hidden" x142 run, top share 0.71. Card's "repeats one word" failure mode REPRODUCED (repeated word differs: card example "fit", ours "time" = prompt's last word; card does not state its test prompt/settings).
- IQ1_S: coherent complete stories in both modes (distinct 0.392 greedy / 0.493 sampled; sampled ends with [end of text]).
- F16/Q4_K_M/IQ2_XXS/IQ1_M: coherent stories, distinct 0.46-0.57; F16 both modes self-terminate at EOS before 200 tokens.
- Base-card example story (cat named Tom): NOT reproduced verbatim under greedy or seed-42 sampling (F16 greedy gives the Lily story); card gives no seed/settings, so exact-text reproduction is not testable as stated.

## Speed / memory (existence records; card makes no speed claim)
llama-bench b12934 -t 4: F16 pp512 54.83, tg128 34.06 tok/s; Q4_K_M pp512 443.87, tg128 91.29 tok/s.
Peak RSS (resource.getrusage, llama-completion Q4_K_M, c512, n64): 148.1 MiB.

## Files
hf-meta-blobs.json, card-README.md, base-card-README.md, gguf-census-*.json, census-*.log, sha256-downloaded.txt, gen-*.txt/.err, gen-analysis.json, ppl-*.log, bench-*.json, eval-original.log, compare*.py, eval_original.py, gen_original.py, stories3.txt, valid-nosep.txt, tinystories-*-sample.txt. Models and venv and base-model/ are NOT archived (SHA256 recorded; models re-downloadable).
