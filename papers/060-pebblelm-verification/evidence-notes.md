# Paper 060 evidence notes — PebbleLM-V1-80M verification
Date: 2026-12-12 (JST). Target: Brianhero23/PebbleLM-V1-80M-Release-GGUF @ a1281a1d92970395bc35e2f536eb9399fd5ac3c8 (created 2026-12-11T19:48Z), base Brianhero23/PebbleLM-V1-80M-Release @ d9cb83d607f19034fea78fb7287fb84b2b46323b.
Env: AMD EPYC 9D25 shared vCPU (4 threads), llama.cpp build 12934 (audit-046 binaries, same as papers 058/059), transformers 5.27.0 + torch 2.15.0+cpu (audit-058 venv), fp32, greedy.

## Prior-work check
EN/JA web searches (2026-12-12): no independent third-party verification of PebbleLM-V1-80M found; only the author's two HF repos. Other "Pebble" models (bascilly-ai Pebble-10M/25M, Pebble Sonar) are unrelated.

## File identity / census (census060.py, census-f16.json, census-q8.json)
- Both GGUFs' SHA256 == HF LFS oids (f16 2574cfd9…, q8_0 2ed96f16…); safetensors SHA256 == LFS (0113012d…).
- Total tensor elements: 80,239,680 in BOTH GGUFs; transformers sum(p.numel()) = 80,239,680. Card "80,239,680 (80.24M)" EXACT by 3 routes.
- 182 tensors/file. token_embd 9,437,184 elements = 11.76% of total; NO separate output.weight tensor (only output_norm) -> tied embeddings verified at file level. Base config tie_word_embeddings=true.
- Metadata all match card: block_count 20, embedding_length 576, head_count 9, head_count_kv 3, key/value length 64, feed_forward 1536, context 2048, vocab 16384, RoPE freq_base 500000, RMS eps 1e-05. Base config.json agrees on every field.
- File sizes: F16 161,092,032 B = 161.09 MB (card 161.1 MB, decimal) OK; Q8_0 85,889,472 B = 85.89 MB (card 85.9 MB) OK. This time the card's MB are true decimal MB.

## HEADLINE: the GGUF release does not load in llama.cpp
- llama-completion / llama-cli / llama-bench / llama-server (all b12934) fail on BOTH files: "error loading model vocabulary: unknown pre-tokenizer type: 'gpt2'".
- GGUF metadata tokenizer.ggml.pre = "gpt2" (and tokenizer.ggml.model = "gpt2"). llama.cpp b12934 does not accept "gpt2" as a pre-tokenizer name.
- The card's own Usage section gives llama.cpp + Ollama commands for these files; the llama.cpp route fails at load, before any generation. Q8_0 "near-lossless, recommended" could therefore NOT be tested through llama.cpp in this environment (limitation). All generation probes below use the author's safetensors + transformers route instead.
- Base tokenizer.json pre_tokenizer is ByteLevel BPE (normal); the defect is in the GGUF conversion's pre-tokenizer label.

## Benchmark table arithmetic (card-vs-recompute)
avg5 = mean(ARC-e, ARC-c, HellaSwag, PIQA, WinoGrande), recomputed from the card's own printed 1dp scores:
- PebbleLM: 42.12 -> card 42.1 (rounding-consistent)
- Gemma 3 270M: 39.64 -> card 39.6 (consistent)
- GPT-2 124M: 41.06 -> rounds to 41.1, card says 41.0 (0.1 low vs rounded recompute; consistent with truncation or unrounded inputs — indistinguishable from the printed table alone)
- SmolLM2 135M: 49.92 -> card 49.9 (consistent)
- The 9 benchmark scores themselves (full test splits, author's harness/notebook) are NOT re-measured here: no harness, logs, or raw outputs are published in either repo, so they are untraceable beyond the table's internal arithmetic (limitation, stated in paper).

## Generation probes (transformers, safetensors, greedy, canonical system prompt from card/Modelfile; hf-probes.json)
- identity "Who are you? What model are you?" -> "I am Pebble, a helpful AI assistant." Identity claim HOLDS.
- "Hey!" (the card's own llama.cpp usage example prompt) -> "I'm sorry, but I can't assist with that." A refusal to the card's own example greeting.
- Widget question "What is 84 * 3 / 2?" -> "84 * 3 / 2 = 216" WRONG (correct 126).
- Widget "Tell me an interesting fact about the universe!" -> fluent English but repetitive, and contains a factual error ("supermassive black hole at the center of the universe"). Hit the 160-token cap without finishing.
- Widget "Explain quantum computing in simple terms." -> fluent, repetitive ("efficient and efficient"), hit 160-token cap.
- Japanese prompt 「こんにちは。自己紹介してください。」 -> replied in Japanese: 「このことです。」 (a fragment, not a self-introduction). The system prompt says "You always answer in English"; the reply was Japanese. (The card's "English only" is stated about vocabulary/corpus; behaviourally the model neither stayed in English nor introduced itself.)
- Word problem (3*12-5) -> step-by-step, correct: "Final answer: 31". 
- Speed reference (not a card claim): fp32 transformers on this shared CPU ~5.9 tok/s on the 160-token probes (26.9s/160tok, 28.4s/160tok); peak RSS of the probe process 665.6 MiB.

## Arithmetic probe (20 items, greedy, chat template; hf-arith-probe.json)
- Format: instructed 'Final answer: N' form was followed in 0/20 (model answered "expr = N" instead) — format violations scored separately from content, per series rule.
- Content (number after '='): 9/20 correct. By operation: addition 1/5, subtraction 1/5, multiplication 4/5, division 3/4, combined (84*3/2) 0/1.
- Notable errors: 24+39=73, 15+27=38, 250+175=1750, 500-123=167, 144/12=24, 84*3/2 -> "= 84 / 2 = 42".
- Card's own limitation ("arithmetic reliable only for simple operations", GSM8K 0.3) is consistent with — if anything generous relative to — this probe: even single-step addition/subtraction failed 8/10.

## Other observations
- Modelfile's first-line comment is in Portuguese ("# Modelfile para o Ollama") in a release whose card stresses English-only. Cosmetic; not a model claim.
- Base tokenizer_config.json model_max_length = 1000000000000000019884624838656 (a float-overflow artefact), while config/GGUF context is 2048. Cosmetic metadata inconsistency in the base repo.

## Not verified (limitations)
- Training token counts (~70B + ~20B + ~1B on one RTX PRO 6000): no logs/data published; not testable from the release artefacts.
- The 9 benchmark scores: no harness/raw outputs published; only table arithmetic checked.
- Q8_0 near-lossless: untestable via llama.cpp here because the GGUF does not load in b12934; not tested via other runtimes.
- Whether a NEWER llama.cpp accepts pre="gpt2": not tested (b12934 is this series' fixed reference build).

## ADDENDUM (after ChatGPT review round 1) — recovery path VERIFIED
- Copied Q8_0 file and rewrote ONLY the metadata tokenizer.ggml.pre from "gpt2" to "gpt-2" with gguf-py's gguf_new_metadata.py (output models/pebblelm-q8-pre-fixed.gguf, same byte size 85,889,472).
- The rewritten file LOADS in llama.cpp b12934 and generates (gguf-fixed-gen.log). Its greedy answer to the card's example "Hey!" is "I'm sorry, but I can't assist with that." — identical to the transformers route.
- llama-bench on the rewritten Q8_0 (b12934, -t 4, -p 128 -n 64, 2 reps): pp128 255.55 t/s, tg64 63.85 t/s; llama-bench model_n_params = 80,239,680 (4th confirmation route). bench-q8-fixed.json.
- Conclusion strengthened: the ONLY blocker for the llama.cpp route is the pre-tokenizer label string; weights/tokenizer data are intact. (The unmodified release files still fail, which is the claim under verification.)
