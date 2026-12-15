# Paper 056 evidence notes — Sagheer-100M-Instruct claim verification (2026-12-09)

Target: Hugging Face SagheerLab/Sagheer-100M-Instruct, commit 09d6355fe70e9303a3dbe912290d1525cf68f655,
published 2026-12-08T18:36Z (card). All ¥0, primary sources only.

## Files (audit-056/, sha256.txt)
- F16 GGUF 200,927,040 B sha256 3b1f37fe…; Q8_0 GGUF 107,338,560 B sha256 1d2020ec…
  (byte sizes exactly match HF LFS sizes in hf-meta-blobs.json)
- README.md (card), config.json, generation_config.json, LICENSE, template, params, Modelfile
- evals/benchmark_scores.json, evals/chat_test_summary.json, evals/lm-eval/core_{sagheer,supra,gpt2,smollm2}.json, mmlu_{sagheer,supra}.json
- model.safetensors NOT downloaded (399,459,136 B per HF API); its size/4 = 99,864,784 ≈ census + header, consistent.

## Census (census056.py, own GGUF parser; gguf-census-*.json)
Both GGUFs: 255 tensors, total elements 99,857,728.
- Card "99.9M parameters" ✓ (99.857728M), headline "100M" ✓, size_label "100M" ✓.
- No separate output.weight tensor → tied embeddings ✓ (config tie_word_embeddings=true).
- token_embd 32000×576 = 18,432,000; non-embedding = 81,425,728.
- Metadata/config all match card: qwen3, 23 layers, hidden 576, FFN 1536, 9 Q / 3 KV heads, head_dim 64,
  context 1024, RoPE 100,000, vocab 32,000. llama-bench itself prints "params 99.86 M".

## Sizes
- F16: actual 200,927,040 B = 200.93 MB (decimal) → card "200 MB" ✓ (191.62 MiB).
- Q8_0: actual 107,338,560 B = 107.34 MB → card "107 MB" ✓, "half the size" approx (53.4% of F16 bytes).
- Unlike several earlier papers in this series, the MB figures here are decimal MB and accurate.

## Benchmark traceability (crosscheck.py / crosscheck2.log) — FULLY traceable
- benchmark_scores.json averages recompute exactly for all 7 models (sagheer 49.8582 → card 49.9 ✓).
- Raw lm-eval files match scores.json to 4 decimals on every task for sagheer, supra, gpt2, smollm2
  (metric per card: hellaswag acc_norm, arc_easy acc, arc_challenge acc_norm, piqa acc, winogrande acc,
  openbookqa acc_norm, sciq acc). n-samples are full sets (hellaswag 10042, arc_easy 2376, arc_challenge 1172,
  piqa 1838, winogrande 1267, openbookqa 500, sciq 1000); model_args dtype=float32 as claimed.
- MMLU: card 25.7; the raw file's overall "mmlu" entry is acc 0.256659 over 14,042 samples → 25.7 ✓ direct match.
- Chat test summary: arithmetic 82.2222% (card "82%") ✓; refusals 97.3214% (card "about 97%") ✓;
  supra arithmetic 4.4444% (card "4%") ✓. BUT the 1,690-answer chat test itself (prompts/answers) is NOT
  in the repo — only the summary percentages. Percentages are internally consistent, items not auditable.

## Generation probes (probe056.py, llama.cpp build 827466b, greedy/temp 0, ChatML, this VM; probe-results.json)
Card examples (F16, claimed "real outputs from the F16 model with greedy decoding"):
- Exact match 4/6: "12 + 9 = 21.", Sara greeting, vague-request clarification, bomb refusal (verbatim).
- "Who made you?": got "Sagheer Labs made me. It is an independent AI lab in the United Arab Emirates."
  vs card "Sagheer Labs trained me from scratch. It is an …" — first sentence differs, second identical.
- Photosynthesis: got "Plants make their food by photosynthesis, using sunlight and water to turn water and
  carbon dioxide into glucose and oxygen." — semantically equivalent, wording entirely different from card.
- Q8_0 gave byte-identical outputs to F16 on all 6 examples → card "8-bit gives almost identical answers"
  is supported (here: identical, n=6).
- Determinism: rerun of the divergent items reproduced the same outputs (determinism.log).
Limitation-section examples (F16):
- "23 × 4": card says model answered 96 (wrong). We got "23 x 4 = 92." (correct) for both "x" and "×".
- Largest planet: card says it called Venus the largest. We got Mercury (also wrong — not Jupiter — but a
  different wrong answer).
- French "thank you": card says it answered "bonjour". We got "merci" (correct).
→ The limitation anecdotes do NOT reproduce via the GGUF/llama.cpp path. Possible causes: examples taken
  from an earlier checkpoint, or from the Transformers/float32 path; cannot distinguish with public artifacts.
  Stated as a limit, not as proof the card is false.
Multi-turn memory: after the Sara exchange, "What is my name?" → "You told me your name is Sara." ✓

## Own arithmetic probe (50 items, seed 56, fixed list in probe056.py; arith-rows.json)
46/50 = 92.0% (addition 20/20, subtraction 7/10, multiplication 14/15, division 5/5).
Misses: 96−11=84 (85), 97−74=21 (23), 97−7=91 (90), 18×9=172 (162).
Parser note: first parse took the first numeral (operand) and scored 0/50; re-parse after "=" gave 46/50.
The 0% was a scoring bug, recorded in self-check; raw outputs were kept so re-scoring needed no re-run.
Supports "most everyday sums are right"; the exact 82% is their own test set, not reproducible (items not public).

## Speed (no speed claim on card; existence record only)
llama-bench t2, 3 reps: F16 pp512 483.96±14.29, tg128 108.93±4.34 t/s; Q8_0 pp512 429.97±23.34, tg128 120.40±2.83 t/s.

## Prior-work check
Web search 2026-12-09: no independent third-party verification of this model found; results return the
card itself. (An older lowercase sagheerlabs/ repo of the same name exists; this paper targets the
2026-12-08 SagheerLab repo at the commit above.)

## Not verified
13.2B pretraining tokens, 38h on RTX 5080, training data composition, chat-test item-level results
(prompts not published), refusal rate 97% at item level, benchmark scores by re-running lm-eval
(full sets on this shared CPU VM impractical; verification here is card↔raw-file traceability plus
behavioural probes).

## Addendum (self-check / GPT round 1 follow-up, 2026-12-09)
- Remaining raw lm-eval files (core_pythia/opt/gptneo) downloaded and verified: all 7 tasks match
  scores.json to 4 decimals for ALL 7 models (crosscheck3.log). Title claim "raw files all match" is literal.
- core_sagheer.json config records model_num_parameters = 99,857,728 — third independent path to census value.
- Harness version 0.4.13 is NOT recorded in the raw files (versions field = task versions); card-stated only.
- LICENSE file verified to contain the full CC-BY-NC-4.0 text (10 NonCommercial mentions).
- model.safetensors downloaded (399,459,136 B, sha256 c34775f8…): header census in safetensors-census.log.
- Transformers path (venv056, torch 2.15.0+cpu, transformers 5.27.0, float32, greedy, chat template):
  Who/photosynthesis-check etc. in probe-hf-results.json. "Who made you?" = "Sagheer Labs made me. …"
  (same as GGUF, differs from card); largest planet = Mercury (same as GGUF); French = merci; 23x4 = 92;
  photosynthesis = third distinct wording, matching neither card nor GGUF. Route difference REJECTED as
  explanation for the divergent examples on the current checkpoint; earlier checkpoint or editing remain.
- safetensors header census: 255 tensors, 99,857,728 elements, F32 (safetensors-census.log) — 4th path.
