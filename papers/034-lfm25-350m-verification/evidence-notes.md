# Paper 034 evidence notes — LFM2.5-350M claim verification (2026-11-28)

## Claims (primary source: official HF model card, local copy lfm25-350m-card.md; blog liquid.ai for conditions)
1. Decode 313 tok/s on AMD CPU / 188 tok/s on Snapdragon Gen4. Blog specifies: AMD Ryzen AI Max 395+, llama.cpp Q4, prefill 1K / decode 100 tokens, peak memory 434MB. Blog's own table lists Snapdragon 8 Elite decode as 15 tok/s (NPU) / 62 tok/s (GPU) — the card's "188 on Snapdragon Gen4" figure does not appear in the blog table (unresolved discrepancy in vendor materials; Snapdragon side NOT tested here).
2. Runs under 1GB memory.
3. 350M params, 16 layers, context 32,768, vocab 65,536.
4. IFEval 76.96 / MMLU-Pro 20.01 / GPQA Diamond 30.64 etc.

## Prior independent work (searched 2026-11-28)
- Oncillo blog (2026-03-31): independent speed/memory measurement of LFM2.5-350M on 7 devices with the Oncillo engine, INT8, single-core decode 30–140 tok/s. Different engine/quant/devices; no llama.cpp x86 server CPU, no IFEval re-measurement.
- Ertas / MarkTechPost / SlideShare: restatements of vendor numbers, not independent measurements.
- Samanvya (M4 llama-bench): LFM2 (previous generation), not LFM2.5.
- No independent IFEval re-measurement of LFM2.5-350M found. Uniqueness of this paper: llama.cpp Q4_K_M on x86 shared cloud CPU (threads/memory incl. context-size dependence) + official-checker IFEval subset.

## Identity / metadata (gguf-metadata.json)
- GGUF LFM2.5-350M-Q4_K_M.gguf: 229,312,224 bytes (exactly the expected size), SHA256 7e6f72643caafc9a68256686638c4d7916f2cec76d1df478d4c3ddcd95a6aed4.
- Tensor element total 354,483,968 (148 tensors) ≈ 354.5M — consistent with "350M" label (rounding).
- block_count 16 ✓; vocab_size 65,536 ✓; head_count_kv pattern shows 6 attention layers (matches card: 10 conv + 6 GQA).
- DISCREPANCY: GGUF lfm2.context_length = 128,000 vs card's 32,768. Treated as: GGUF carries 128k max; card states 32,768 supported context. This matters for memory (below).

## Speed (bench-results.json; llama.cpp b12818, llama-bench -p 512 -n 128 -r 3)
Env: AMD EPYC 9D25, cpu_count 4, effective ~1.5 vCPU shared cloud VM, MemTotal 8,124,900 kB.
- t1: pp512 174.03 ±2.69, tg128 59.75 ±0.64
- t2: pp512 234.99 ±10.40, tg128 69.47 ±1.69  (best decode)
- t4: pp512 184.78 ±5.13, tg128 36.77 ±2.80  (slowest — thread reversal on shared CPU)
- Best tg 69.47 = 22.2% of claimed 313 (different CPU class: Ryzen AI Max 395+ is a 16-core desktop APU; direct falsification NOT claimed).

## Memory (rss034.py, RUSAGE_CHILDREN ru_maxrss; llama-cli -st, -n 32, t2)
- ctx 4096: peak RSS 447.2 MB (vendor AMD figure 434MB — close)
- ctx 32768 (card context): 784.3 MB — under 1GB ✓
- ctx default (0 → GGUF 128,000): 1,904.8 MB — OVER 1GB. "Under 1GB" is conditional on context size; default llama-cli allocation with this GGUF breaks it.
Note: /usr/bin/time absent in VM; dedicated script used. RSS includes mmap'd model pages touched.

## IFEval subset (ifeval-results.json, ifeval-responses.jsonl)
- Official input_data.jsonl (541), first 60 prompts, llama-server (t2, ctx 4096), card-recommended sampling temp 0.1 / top_k 50 / repetition_penalty 1.05, max_tokens 1024 (4/60 responses hit the cap).
- Scoring: OFFICIAL google-research instruction_following_eval code (instructions.py / instructions_registry.py fetched from GitHub; imports adjusted to local module names only). Loose = official-style variants (original, asterisk-stripped, first-line-dropped) approximated locally.
- Results: strict prompt-level 70.00% (42/60), strict instruction-level 79.57% (74/93), loose prompt-level 73.33% (44/60), loose instruction-level 81.72% (76/93).
- Weak types: combination:repeat_prompt 0/4, keywords:letter_frequency 0/5 strict (1/5 loose), language:response_language 0/3. Strong: JSON format 6/6, no_comma 7/7, lowercase 6/6.
- Total completion tokens 14,809; generation took 279 s. NOT comparable head-to-head with vendor 76.96: subset (first 60, not random), Q4_K_M GGUF vs presumably BF16 original, max_tokens cap.

## Not verified
- Snapdragon 188 tok/s (no device; also inconsistent with vendor blog table).
- MMLU-Pro / GPQA / BFCL / other bench table values (not re-run; IFEval subset only).
- 28T training tokens, H100 40.4K tok/s throughput.
- Full 541-question IFEval.
