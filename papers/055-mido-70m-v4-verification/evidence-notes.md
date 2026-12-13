# Paper 055 evidence notes — MiDo-70M v4 claim verification (2026-12-08)

Target claims: Hugging Face model card of SmallAICreator/MiDo-70M-v4 (base repo) and
mradermacher/MiDo-70M-v4-GGUF (GGUF conversion repo). All ¥0, primary sources only.

## Downloads (audit-055/, sha256 in sha256.txt)
- MiDo-70M-v4.Q4_K_M.gguf 49,468,192 B; Q8_0 76,635,424 B; f16 142,621,984 B
- config.json (base repo root), eval_results/lmeval_main_results.json + lmeval_extras_results.json
- Cards saved: card-README-base.md, card-README-gguf.md; HF API meta: hf-base-meta.json, hf-gguf-meta.json

## Tensor census (census055.py, own GGUF parser; gguf-census-*.json, census-*.log)
All 3 quants identical: 167 tensors, total elements 70,403,456.
- Claim "70.4M parameters" → EXACT match (70,403,456).
- token_embd.weight dims [512, 49152] = 25,165,824; non-embedding = 45,237,632 → claim "45.2M non-embedding" ✓.
- No output.weight tensor → tied embeddings ✓ (config tie_word_embeddings=true).
- Tensor types Q4_K_M: F32 61, Q6_K 15, Q4_K 91 (a genuine K-quant mix, attn/output in Q6_K per standard Q4_K_M recipe — recorded as observed).
- Architecture (config.json AND GGUF metadata agree): qwen3, 15 layers, hidden 512, FFN 1536,
  8 Q heads / 2 KV heads, head_dim 64, context 2048, vocab 49,152, RoPE theta 10000 → all card values ✓.
- safetensors (base repo, all 4 variants) 140,825,376 B each; 70,403,456×2 (bf16) = 140,806,912; diff 18,464 B = header/metadata. Consistent.
- llama-bench itself prints "params 70.40 M".

## Card arithmetic (crosscheck.log) — ALL recompute exactly
- Six-task avg: Chat (44.53+27.13+34.41+34.85+64.09+51.70)/6 = 42.78 ✓; Base = 41.80 ✓;
  v3 Chat 40.76 ✓; v3 Base 40.18 ✓; Pythia-70M 36.57 ✓; Falcon five-task avg 42.44 ✓.
- Training tokens 5.70+5.24+5.23 = 16.17B ≈ "about 16.2B" ✓. "+2.0 over v3": 42.78−40.76 = 2.02 ✓.
- LAMBADA chat-vs-chat +8.17 (card "+8.2"/"+8") ✓; HellaSwag +2.27 ("+2.3") ✓; PIQA SFT/DPO lift +3.43 ("3.4") ✓;
  LAMBADA chat cost −0.35 ("only 0.35") ✓; Winogrande +1.98 ("+2.0") ✓.

## Repo eval JSON vs card table — MISMATCH of traceability (not of arithmetic)
lmeval_main_results.json config: pretrained=/tmp/mido_v4_sft/sft (the SFT checkpoint), dtype float32,
batch_size 8, limit null (full sets; arc_easy sample_len 2376) — protocol matches the card's stated protocol.
Its model_num_parameters = 70,403,456 (matches census exactly).
Scores (×100): ARC-E 45.08, ARC-C 25.68, HellaSwag 33.80, LAMBADA-openai 34.60, PIQA 63.98,
Winogrande 51.85, SciQ 72.50; BLiMP mean over 67 subtasks 78.81.
Card columns: v4 Chat (final/DPO) ARC-E 44.53 / ARC-C 27.13 / HS 34.41 / LAM 34.85 / PIQA 64.09 / WG 51.70 / SciQ 73.10 / BLiMP 77.28;
v4 Base ARC-C 27.22, BLiMP 79.65 etc.
→ The JSON matches NEITHER column (max deviation ARC-C: 25.68 vs 27.13/27.22, ≈1.1 stderr (stderr 1.28pt);
others within ~1 stderr). Explanation available in the card itself: the JSON is the SFT checkpoint's run,
the card's "Chat" column is the DPO (final/) checkpoint, and the card publishes no SFT-only column;
no eval_results file exists under final/ or pretrain-final/. So the headline 42.78 cannot be traced to any
raw eval file in the repo; the only raw file present yields a six-task average of 42.50 for a different
checkpoint (SFT) that the card does not tabulate. SFT six-avg from JSON = 42.50.
Extras JSON: commonsense_qa acc 19.57, openbookqa acc_norm 33.0 — not tabulated on the card (no conflict).

## GGUF size table (mradermacher card) vs actual bytes
Q4_K_M: table 0.1 GB vs actual 49,468,192 B = 0.049 GB (2.0x over). Q8_0: table 0.2 vs 0.077 GB (2.6x over).
f16: table 0.2 vs 0.143 GB (1.4x over). All overstated; 1-decimal GB display is too coarse at this size —
bytes are the only reliable figure. (Direction is safe: files are smaller than advertised.)

## Run test (this VM, shared vCPU, llama.cpp build 827466b)
llama-bench Q4_K_M, 2 threads, 3 reps: pp128 1337.35 ± 48.79 t/s; tg128 216.84 ± 15.57 t/s.
llama-cli greedy, card's own ChatML example "What do bees make?" → "Bees make honey using pollen."
(correct, terminates with im_end; gen 71.7 t/s in that interactive run — single-run, not used as a speed claim).
No speed claim is made on either card, so run results are existence/sanity evidence only.

## Prior-work check
Web search (2026-12-08): no MiDo-70M-specific independent verification found. A generic bot audit of
SLM parameter claims exists (Compactbot/slm-parameter-audit), which is a different scope (param counts
across many models, no benchmark-table or eval-file traceability check for this model).

## Not verified (stated as limits)
Training tokens 16.2B, distillation from SmolLM2-360M, training-data shingle overlap 0.035%, DPO/SFT step
counts, Kaggle TPU 7.3h compute — no public artifacts to check against; not verified.
Benchmark scores themselves were not re-run (lm-eval full sets on this shared CPU VM are impractical;
the check performed is card↔raw-file traceability, not re-measurement).
