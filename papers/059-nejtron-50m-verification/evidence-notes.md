# Paper 059 evidence notes — Nejtron-50M-Base verification
Date: 2026-12-11 (JST). Target: Jadro-ML/Nejtron-50M-Base-GGUF @ 92e16c930f61b2a5a0a9ce0b08015ebdff3eedad (published 2026-12-09T16:26:11Z), base Jadro-ML/Nejtron-50M-Base @ ad6cf74e0ca475d221b47a19de429a35240d6530, sibling Jadro-ML/Nejtron-25M-Base @ e77563acc17007d084d3eb471e9d02a5b7c5ad3c.
Env: AMD EPYC 9D25 shared vCPU (4 threads), llama.cpp build 12934 (same binaries as paper 058), transformers in audit-058 venv (torch CPU + sentencepiece).

## Prior-work check
EN/JA web searches (2026-12-11): no independent third-party verification of Nejtron-50M found; only author's HF pages (incl. the 100M card's comparison table, author self-report) and the mradermacher requant repo.

## Census (census059.py, gguf-census.json)
- All 7 downloaded GGUFs (F16/Q8_0/Q4_K_M/IQ2_XXS/IQ1_M/IQ1_S/Q1_0): 128 tensors, total 51,919,360 elements = "51.9M" EXACT. transformers sum(p.numel()) = 51,919,360; llama-bench model_n_params = 51,919,360.
- Metadata/config: 14 layers, hidden 512, heads 8 (KV 8), FFN 1536, ctx 512, vocab 8192, RoPE theta 10000, RMS eps 1e-6 — all match. tie_word_embeddings=true; GGUF has token_embd + output_norm only, no separate output tensor.
- add_bos_token=false, eos id 3 in both config.json and GGUF metadata.
- Base safetensors 207,691,576 B = 207.7 MB -> card "208 MB" correct (decimal, rounded). SHA256 of all 7 GGUFs + safetensors == HF LFS records.
- Tokenizer: tokenizer.model SHA256 identical between 50M and 25M repos -> "same tokenizer" verified at file level. Prompt tokenisation: llama-tokenize [439,447,268,410] == SentencePiece [439,447,268,410].

## Sizes / bpw (bpw-table.csv, card-vs-lfs.json)
- Card size column: 30/30 match LFS bytes at decimal MB, 1dp rounding.
- bpw recompute = LFS bytes*8/51,919,360: 21/30 match card at 1dp rounding; 9 mismatches, ALL card 0.1 BELOW rounded recompute (Q5_K_M 5.7 vs 5.753, Q4_K_M 4.9 vs 4.955, Q4_1 5.1 vs 5.165, IQ4_XS 4.4 vs 4.476, Q3_K_L 4.4 vs 4.458, IQ3_XS 3.5 vs 3.551, IQ3_XXS 3.2 vs 3.254, Q2_K 3.2 vs 3.270, IQ2_M 2.9 vs 2.976). Max deviation 0.076 bpw.
- Truncation instead of rounding matches 26/30 (fails on Q5_1/IQ3_M/IQ2_S/IQ1_M, where card equals the rounded value). Denominator scan 50.0M-54.0M: best 27/30 at ~52.45M. No single rule reproduces 30/30; mechanism not identified (same pattern as 058: 5/30 off there).

## Token-table precision claim
- token_embd = 4,194,304 elements = 8.08% of all parameters (vs 5.97% in the 100M sibling).
- Stored types/payloads: F16 file F16 8,388,608 B (8.06% of file); Q8_0 file Q8_0 4,456,448 B (8.04%); Q4_K_M and Q1_0 files Q6_K 3,440,640 B (10.70% / 33.05% of file); IQ2_XXS/IQ1_M/IQ1_S files Q5_K 2,883,584 B (18.30% / 20.29% / 21.71%). Higher-precision embedding verified in all 7 downloaded files.

## Training arithmetic (base card)
- 126,953 steps * 16 * 512 = 1,039,998,976 ≈ 1.04B OK; /51,919,360 = 20.03 ≈ "about 20 tokens per parameter"; 1.04B/532M = 1.95 ≈ "about 2 passes"; warmup 1,000 = 0.79% of steps; exp(1.068) = 2.910 ≈ "perplexity 2.9" OK.
- vs 25M card: layers 14/6 = 2.33 ("more than twice" OK); tokens seen 1.04B/500M = 2.08 ("twice" OK); 25M steps*8192 = 499,998,720 ≈ 500M consistent; recipe differences: warmup 600 -> 1,000 steps, GPU RX 6800 -> RX 9060 XT; LR/optimiser/clip identical.

## Validation loss reproduction (transformers, author's code path; eval_original.py, eval_files.py)
Sample: first 80 complete stories of TinyStoriesV2-GPT4-valid.txt (same sample files as 058).
- validation per-story+EOS 1.0227 (PPL 2.7808, 15,980 tok); packed-with-EOS 512-block 1.0815 (PPL 2.9490, 15,841 tok). Claim 1.068 lies between the two protocols (packed is +0.0135 above claim).
- 3-story subset per-story+EOS 1.0363 (PPL 2.8187).
- train sample (80 stories): per-story 0.9661, packed 1.0127 — train below validation by ~0.06-0.07 nats.

## Runtime gap — replication of the 058 finding on a second model
- stories3.txt (same file/protocol as 058): HF loss 1.2617 vs llama.cpp F16 PPL 5.5501 (loss 1.7138) -> gap +0.4521.
- valid-nosep.txt (80 stories): HF loss 1.3099 vs llama.cpp F16 PPL 7.6383 (loss 2.0332) -> gap +0.7233. (058: +0.512 / +0.620 on the 100M model.)
- BUT greedy generation "Once upon a time" (200 tok): transformers original and llama.cpp F16 produce the IDENTICAL story (Lily/frog/celery), both self-terminating at EOS. Tokenizer IDs identical. Argmax behaviour matches; probability levels differ. De-permutation / own-reconversion controls from 058 were NOT repeated here (limitation).

## Generation claims (llama-completion b12934, prompt "Once upon a time", n=200, seed 42; analyze_gen.py)
- Q1_0 greedy: "called" x136 run, top-word share 0.667, distinct ratio 0.029. Sampled: "as" share 0.736, run 109. Card's "repeats one word over and over" REPRODUCED (word differs; card states no prompt/settings).
- IQ1_S: coherent complete stories both modes (distinct 0.446/0.528; sampled ends [end of text]). F16/Q8_0/Q4_K_M/IQ2_XXS/IQ1_M: coherent, distinct 0.375-0.571; F16 both modes self-terminate at EOS.
- Base-card example story (Lily with a notebook): NOT reproduced verbatim under greedy or seed-42 sampling (greedy gives Lily/frog/celery in both runtimes); card gives no seed/settings, so exact-text reproduction is not testable as stated.
- PPL ladder (stories3, llama.cpp): F16 5.5501 / Q8_0 5.5647 / Q4_K_M 5.6892 / IQ1_S 8.8968 / Q1_0 1540.6449. Loss deltas vs F16: Q4_K_M +0.0248, IQ1_S +0.4719.
- valid-nosep Q4_K_M PPL 7.7787 vs F16 7.6383.

## Speed / memory (reference only; card makes no speed claim)
llama-bench b12934 -t 4: F16 pp512 326.81 / tg128 77.09 tok/s; Q4_K_M pp512 674.94 / tg128 136.48 tok/s. Peak RSS (llama-completion Q4_K_M, n64): 86.7 MiB.
Note: an earlier bench run's JSON files were lost in a runtime restart and were re-measured cleanly; the first transformers eval was also interrupted by that restart and re-run alone to completion.

## Files
hf-meta-*.json, card-README.md, base-card-README.md, base25-card-README.md, gguf-census.json, census059.py, bpw-table.csv, card-vs-lfs.json, sha256-downloaded.txt, gen-*.txt/.err, gen-original.log, eval-original.log, eval-files.log, eval_original.py, eval_files.py, gen_original.py, ppl-*.log, bench-*.json, fig1-quant-ladder.png, makefig059.py, stories3.txt, valid-nosep.txt, tinystories-*-sample.txt. Models/venv/base-model are NOT archived (SHA256 recorded; re-downloadable).

## ADDENDUM (after ChatGPT review round 1) — bpw mechanism SOLVED, claim C verified 30/30
- Header-only census of the remaining 23 files (range-fetched first 4MiB, custom GGUF header parser gguf_header_parse.py): ALL 30 files have 128 tensors / 51,919,360 total elements. Embedding types across all 30: Q6_K x21, Q5_K x7, F16 x1 (native), Q8_0 x1 (native) — in every file the embedding is kept at higher precision than the body quant. Claim C verified 30/30, not just 7/7. Results in allfiles-census.json.
- bpw: data_start (first tensor's absolute offset) = 200,064 B for 29 files, 199,840 B for F16. Recomputing bpw as (LFS bytes - data_start)*8/51,919,360, rounded to 1dp, matches the card for 30/30 files. The card's bpw is computed on tensor-data bytes only (excluding the ~200KB GGUF header/metadata). The naive file-size recompute overstates bpw and made 9 card values look 0.1 low. Overhead scan: any constant 168,785-218,735 B gives 30/30, and the true data_start falls inside.
- RETRO-CHECK on paper 058 (100M): same formula (data_start 200,064 / 199,840, total 105,404,160) turns 058's bpw matches from 25/30 (file-based, as published) into 30/30. Paper 058's "bpw 5/30 inaccurate" conclusion was therefore wrong; paper 059 carries the correction explicitly.
