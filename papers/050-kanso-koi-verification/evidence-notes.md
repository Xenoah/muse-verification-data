# Paper 050 evidence notes — Kanso Koi 1.0 GGUF verification (2026-12-06 JST prep run)

Target: BuilderHelm/Kanso-Koi-1.0-GGUF, HF sha 31ae314c86a7c0e414dd1e145b429b9e6dfacfb6 (HF API; lastModified 2026-11-06T21:27:05Z; createdAt 2026-11-03; downloads 907 at fetch time).
Primary sources fetched verbatim: card-README.md (10,664 bytes, GGUF repo), mlx-card-README.md (6,739 bytes, BuilderHelm/Kanso-Koi-1.0 MLX repo). HF API meta: hf-api-meta.json; tree with LFS: hf-tree.json.

Claims under test (GGUF card unless noted):
- C1: File-size table for 5 files (1.28 / 1.47 / 1.67 / 2.17 / 4.07 GB) + published SHA-256 list.
- C2: "Parameters 1.7B" (base Qwen3-1.7B + merged LoRA rank 32 scale 2.0).
- C3: "Context Length 32,768 tokens; 1,024 is sufficient for dictation".
- C4: Six acceptance-run example outputs (Q4_K_M) + the Python example output ("The budget is $2,500.50.").
- C5: eval_v500 table (Q4_K_M: WER 5.34%, exact match 67.6%, Punct F1 0.875, capitalization 99.0%, new content 2.0%, speed 94 tok/s; Q5_K_M best WER 4.75%) on Apple M5; text says GGUF ran on "llama.cpp CPU backend" while the speed footnote says "Speed is decode throughput on the Metal backend" — internal inconsistency in the card itself.
- C6: Limitations statements: spoken email "anna at example dot com" becomes "Anna at example.com"; "Koi generates invented text for empty input" (Required Settings section).
- C7: License Apache-2.0.
- C8 (cross-card tension): MLX card (Ship format section) says "Do NOT merge the adapter into the weights: fusing measurably damages behavior (money ITN and filler deletion)" and ships base+adapter applied live; GGUF card Model Conversion step 1 says the adapter was merged into the BF16 weights in FP32. The GGUF edition therefore does exactly what the source edition warns against; its defence is its own acceptance test vs the MLX release (120-case frozen suite, criteria published).

## 1. File identity and sizes (hf-tree.json LFS sizes; card table)
- Q4_K_M 1,282,439,008 B = 1.282 GB → card 1.28 GB MATCH. Q5_K_M 1,471,805,280 = 1.472 → 1.47 MATCH. Q6_K 1,673,006,944 = 1.673 → 1.67 MATCH. Q8_0 2,165,038,944 = 2.165 → 2.17 MATCH (rounds up). F16 4,069,678,944 = 4.070 → 4.07 MATCH. 5/5 at the card's 2-decimal GB precision.
- Downloaded Q4_K_M: size exact; sha256 535dc4bfa2ece037a4ee3e777906aeca30627b721df8418137c314ca3d9f04ec == card's published checksum == HF LFS oid. All measurements use this hash-verified file.
- Note: the Q4_K_M file is 544 bytes larger than a stock Qwen3-1.7B Q4_K_M GGUF found in search results (1,282,439,552 for tauqir02's build — different converter, for orientation only, not used as evidence).

## 2. GGUF census (census050.py, gguf-census-q4km.json)
- 311 tensors, total elements 2,031,739,904 == HF API gguf.total == llama-bench model_n_params. Types: Q4_K 169, Q6_K 29, F32 113. file_type 15 (Q4_K_M).
- token_embd.weight: 151,936 x 2,048 = 311,164,928 (Q4_K). output.weight: separate tensor, same shape, 311,164,928 (Q6_K). Body (excluding both): 1,409,410,048. Excluding only token_embd (tied-counting convention): 1,720,574,976 ≈ 1.72B.
- Verdict on C2: "1.7B" is Qwen's official model name and is closest to the tied-counting figure (1.72B, +1.2% over 1.7B). It is NOT the shipped tensor total (2.03B, +19.5% over 1.7B). The GGUF file's own metadata disagrees with both: general.size_label = "2.0B", and general.name = "Kanso Koi 1.0 M2 original-base F16 control" — an internal working name that does not match the product name on the card (leftover metadata, stated as observation).
- Metadata: architecture qwen3; block_count 28; embedding 2048; feed_forward 6144; heads 16 / KV heads 8; head dim 128; vocab 151,936 (tokenizer tokens count consistent); context_length 40,960; tokenizer normalizer NFC = 1 (consistent with card's "Input Text: Unicode NFC").

## 3. Context length (C3)
- Card property table: 32,768. GGUF metadata qwen3.context_length: 40,960. Upstream Qwen3-1.7B is documented at 32,768 native context while its max_position_embeddings is 40,960 (independent GGUF converter cards state both numbers side by side). So the card follows the upstream *documented* context and the file carries the *positional* maximum; the two numbers describe different quantities, but a reader of the GGUF card alone cannot tell which one the file enforces — llama.cpp will allocate up to 40,960.
- KV cache arithmetic (f16): 28 layers x 8 KV heads x 128 dim x 2 (K+V) x 2 B = 114,688 B/token = 112 KiB/token. At the card's recommended c=1024: 112 MiB. At 32,768: 3.5 GiB; at 40,960: 4.375 GiB. The card's "1,024 is sufficient for dictation" is consistent with its own "tested up to about 55 words" limitation.

## 4. Acceptance examples reproduction (C4, C6)
Protocol (fixed before running): llama-cli b12934 (audit-046 binaries), Q4_K_M hash-verified file, card's exact system prompt, card's exact prompt format (ChatML, empty think block, no BOS), greedy (temp 0), seed 42, t=4, c=1024, max 200 tokens. Runner: run_acceptance.py (first pass used llama-cli -st; llama-completion in this build is also interactive and was abandoned — test-completion.out/.err kept). Outputs extracted mechanically from the raw logs (acceptance-extracted.json; segment between "[Start thinking]" and "[ Prompt:").
- ex1 filler: "Please check the second paragraph." == card EXACT
- ex2 money: "The receipt totals $18.60." == card EXACT
- ex3 correction: "Send it on Tuesday." == card EXACT
- ex4 run-on: "The draft is ready. I will send it this afternoon. Please check the figures first." == card EXACT
- ex5 protected path: "The path is /tmp/zenvoice-test/output.txt." == card EXACT
- ex6 app context: "Hey team, the draft is ready." == card EXACT
- ex7 Python example money: "The budget is $2,500.50." == card EXACT
→ 7/7 exact matches, including both money-ITN cases — the very behaviour the MLX card says merging damages. On these published examples, no damage is visible; the published examples are of course the vendor's own selection (7 cases, not the frozen 120-case suite, which is not published).
- ex8 limitation email: input "anna at example dot com" → output "Anna at example.com" — exactly the imperfect restoration the card's Limitations section describes. MATCH with the stated limitation.
- ex9 empty input (whitespace only): model generated invented reasoning-style text ("Okay, so I need to figure out what the user is asking...") instead of empty output — confirms the card's warning "Koi generates invented text for empty input" and why the card's client code skips empty input. MATCH with the stated warning.

## 5. Speed — llama.cpp b12934, this VM (shared vCPU, ~1.5 CPU quota)
- Q4_K_M t=4: pp512 37.68 +- 2.49 tok/s; tg128 8.53 +- 0.55.
- Q4_K_M t=2: pp512 47.54 +- 1.27; tg128 14.91 +- 0.25. (Thread inversion under quota, same pattern as papers 043-049.)
- Card's 94 tok/s is Apple M5 Metal decode; this VM's best tg128 (14.91) is 15.9% of that. Hardware and backend differ, so this does not refute the card figure; it quantifies what the same file does on a weak shared CPU. Files: bench-q4km-t4.json, bench-q4km-t2.json.
- Card internal inconsistency (C5): the Benchmark paragraph says "GGUF files ran on the llama.cpp CPU backend" and two lines later "Speed is decode throughput on the Metal backend." Both sentences are in the card; which backend produced the quality metrics vs the speed column cannot be determined from the card.

## 6. Peak RSS (rss.py, VmHWM sampling; Q4_K_M, llama-cli -st, c=1024, 32 tokens)
- Peak RSS 2,062.9 MiB (sampled) / 2,062.5 MiB (rusage). Tensor data is 1,276,487,680 B (llama-bench model_size) and f16 KV at c=1024 is 112 MiB; the rest is runtime/repack overhead in this build. No GGUF-card RSS claim exists; the MLX card's "Peak memory 1.19 GB" is for the MLX bundle under mlx-swift-lm, a different runtime — not directly comparable, recorded for orientation only.

## 7. License (C7)
- Card metadata and License section: Apache-2.0, following Qwen3-1.7B. The GGUF repository itself contains NO separate LICENSE file (siblings: .gitattributes, 5 GGUF, README.md, assets/) — the license is asserted by card metadata/link only. Consistent as stated, with that caveat.

## 8. eval_v500 (C5) reproducibility
- The 500-dictation suite, the frozen 120-case acceptance suite, and their reference outputs are NOT published in either repository (checked both cards and the GGUF repo tree). WER / exact-match / Punct F1 figures therefore could NOT be independently reproduced in this audit; only the 7 published example outputs (section 4) were reproducible, and they matched 7/7. Category subtotals in the card do sum to 500 (72+94+43+62+105+64+60 = 500) — internal arithmetic verified.

## 9. Prior-research / independent verification check (web search, 2026-12-06)
- Searches: "\"Kanso Koi\" ZenVoice dictation independent review benchmark verification" and Qwen3-1.7B parameter/context background. Hits were the vendor's own cards (Koi MLX, Koi 0.8, Satori) and auto-generated summaries (HF//RADAR for the base model). No independent measured verification of the GGUF edition's eval table was found.
- Base-model background (for C2/C3 interpretation): Qwen3-1.7B total 2,031,739,904 parameters in the released weights; documented context 32,768 with max_position_embeddings 40,960.
