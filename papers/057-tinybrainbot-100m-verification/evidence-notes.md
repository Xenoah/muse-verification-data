# Paper 057 evidence notes — TinyBrainBot-100M-v5.1-Base claim verification (2026-12-09)

Target: Hugging Face nkthebass/tinybrainbot-100m-v5.1-base, commit adc9aa2036e900f1aa1d80fcc368998c745639a3,
created 2026-10-31, last modified 2026-11-23 (HF API, hf-meta.json). All ¥0, primary sources only.

## Files (audit-057/, sha256.txt) — local SHA-256 == HF LFS sha256 for all 3 GGUFs
- F16 GGUF 200,989,728 B sha256 be8a0c53… (HF LFS size 200,989,728 ✓)
- Q8_0 GGUF 107,170,848 B sha256 9a37a028… (HF 107,170,848 ✓)
- Q4_K_M GGUF 66,207,264 B sha256 feb5d887… (HF 66,207,264 ✓)
- README.md (card), config.json, tokenizer_config.json, added_tokens.json, hf-meta(-blobs).json
- model.safetensors NOT downloaded: HF size 200,197,496 B; census total x2 bytes (F16) = 200,185,344;
  difference 12,152 B is consistent with a safetensors header. No eval/result files exist in the repo
  (file list in hf-meta.json: only card, configs, tokenizer, weights) — unlike paper 056, NO raw
  benchmark logs are published.

## Census (census057.py = 056 parser; gguf-census-*.json, census-*.log) — all 3 GGUFs identical counts
110 tensors, total elements 100,092,672 in each of F16 / Q8_0 / Q4_K_M.
- Card "100.1M" ✓ (100.092672M). llama-bench also prints "100.09 M".
- token_embd 768x32000 = 24,576,000 → card "24.6M tied embedding" ✓.
- Non-embedding = 75,516,672 → card "75.5M" ✓. No output.weight tensor (only output_norm) → tied ✓
  (config tie_word_embeddings=true).
- Tensor types: F16 file = 85 F16 + 25 F32; Q8_0 = 85 Q8_0 + 25 F32; Q4_K_M = 72 Q4_K + 13 Q6_K + 25 F32.
- Metadata/config all match card: llama arch, hidden 768, 12 layers, FFN 2048, 12 Q / 4 KV heads,
  head_dim 64 (key/value length 64), context 1024, RoPE base 10,000, vocab 32,000 (token list length),
  RMS eps 1e-5, tokenizer.ggml.add_space_prefix = 0 (false) ✓ card's GGUF note. License metadata apache-2.0 ✓.

## Sizes (decimal MB accurate, same pattern as 056)
- F16: 200,989,728 B = 200.99 MB → card "201 MB" ✓ (191.68 MiB).
- Q8_0: 107,170,848 B = 107.17 MB → card "107 MB" ✓ (102.21 MiB).
- Q4_K_M: 66,207,264 B = 66.21 MB → card "66 MB" ✓ (63.14 MiB).

## Benchmark table arithmetic (crosscheck057.py / crosscheck.log)
- Card scores (acc_norm): HellaSwag 34.98, ARC-E 57.15, ARC-C 34.47, PIQA 67.52, ArithMark-3 47.00.
  The README model-index YAML carries the identical 5 values ✓ internal consistency.
- "beats v3 on every task" ✓ (all 5 values above v3 row).
- Intelligence Index 26.07 is NOT the mean of the 5 scores (mean = 48.224) nor of the raw-acc row
  (47.722); the same holds for every other row of the table (v3 mean 44.204 vs Int 20.97, etc.).
  The card gives no formula — it only attributes the Index to the Open SLM Leaderboard. NOT derivable
  from the card's own numbers; no raw eval logs in the repo to trace any of the 5 scores either.
  (The sibling v5.1-Instruct card states the Index "uses the full sets plus ArithMark-3, 0-shot" —
  still no formula.)
- Training arithmetic that IS checkable passes: 25.06B + 4.56B = 29.62B ≈ card "29.6B" ✓;
  continuation data shares sum to exactly 100% (30+23+21+11+6.5+4.5+3+1) ✓; intro "4.6B" ≈ 4.56B ✓.
- ArithMark held-out claim (1,380 unseen problems, 40.7 vs public 47.0): no data published → untraceable.

## Speed (no speed claim on card; existence record, llama-bench build 827466b, t2, this VM)
- Q4_K_M pp128 852.22±105.66, tg128 175.81±24.20 t/s (3 reps).
- Q8_0 pp128 468.14±71.84, tg128 139.97±0.11 t/s (2 reps).

## Own arithmetic probe (probe057.py / probe057b.py, Q4_K_M, greedy, llama.cpp; probe-results*.json)
40 items, seed 57 (add 12, sub 8, mul 12, div 8), same item set in both formats.
- Format A (few-shot completion "Q: 8+50= A:"): 0/40. All 40 were format violations — the model never
  emitted a numeral answer; every item continued with generic prose beginning "The core principle is
  that the sum of ..." regardless of operands.
- Format B (natural "Question: What is 8 + 50?\nAnswer:"): 0/40 by first-numeral scoring. Manual
  stated-answer rescore (probe-natural-rescore.json): only 8/40 first lines state any value via an
  "is N" pattern and several of those are spurious echoes; the single unambiguous stated-and-correct
  answer is 53+16=69. Clear stated-but-wrong: 68+44=82, 58+84=102, 90-85=95. 32/40 state no value.
- Scoring-bug history (kept, cf. 056): first run scored 0/40 because llama-cli's banner/spinner
  polluted stdout (parser read the banner); second run extracted after the echoed prompt and still
  found format violations — outputs preserved in probe-results.json so scoring is auditable.
  llama-cli conversation mode applies the GGUF chat template; even with --chat-template "" the terse
  format produced the same generic prose, and plain prompts behave as completions
  ("The capital of France is" -> "The capital of France is Paris. ..."), so the 0/40 is the model's
  generative behaviour in these formats, not a harness artifact alone.
- Interpretation guard: the card's ArithMark-3 47.0 is acc_norm (loglikelihood-style scoring under
  lm-eval / bencharithmark-3.py), NOT free generation. Our probe does not refute 47.0; it shows that
  generative arithmetic — asking the base model to produce the answer — is ~0 in both formats tried.
- Determinism: card quick-start prompt ("The water cycle begins when the sun heats water in oceans
  and lakes, causing it to") run twice greedy -> byte-identical, sensible continuation
  ("...when water evaporates, condenses into clouds, and falls as precipitation. ...").
  Card claim "greedy output matches (transformers)" itself not tested on the transformers path.

## Prior-work check
Web search 2026-12-09: no independent third-party verification of this model found; results return
the card itself and the sibling Instruct card.

## Not verified
All 5 benchmark scores and the Intelligence Index (no raw logs, no formula, re-running full
lm-eval sets on this shared CPU VM impractical), ArithMark held-out 40.7, 29.6B training tokens and
data composition / decontamination claims, transformers-vs-GGUF greedy equivalence.

## Addendum (self-check / GPT round 1 follow-up, 2026-12-09)
- F16 subset probe (probe057f16.py, probe-results-f16-subset.json): terse format, first 10 items,
  0/10 — same behaviour (generic prose "The core issue is the **symmetry of ...", no numeral answer).
  Quantization is therefore not the explanation for the terse-format 0/40.
- Bench environment: AMD EPYC 9D25 (shared vCPU), Linux 7.0.0-56-generic, llama-bench -t 2.
