# Paper 051 evidence notes — Akal-Nano-270M-GGUF verification (2026-12-06 JST)

Target: akal-lm/Akal-Nano-270M-GGUF, commit 4eb5351152b8ac7b7aa2ba91ee371f1bd56b89c8 (HF API sha; lastModified 2026-11-17; downloads 466 at fetch). Card saved verbatim: card-README.md (9,196 bytes, raw at pinned commit). HF API meta: hf-api-meta.json; tree with LFS: hf-tree.json. NOTE: card contains the developer's personal email — never copied into paper/figures/public evidence.

## 1. File identity (download.log, sha256.txt, hf-tree.json)
All 3 GGUFs downloaded from resolve URLs at the pinned commit; SHA-256 == HF LFS oid for every file:
- q4_0: 241,574,624 B, sha e90ec3c5…e18d ✓
- q4_k_m: 253,115,104 B, sha fd4e6024…02a4 ✓
- q8_0: 291,545,824 B, sha 8e997b6b…ad76 ✓
Card sizes "230.4 / 241.4 / 278.0 MB": exact match ONLY as MiB (241,574,624 B = 230.40 MiB; 253,115,104 B = 241.38 MiB; 291,545,824 B = 278.03 MiB). As decimal MB the files are 241.6 / 253.1 / 291.5 MB (+4.9% each). Verdict: numbers are MiB values labelled MB.
- imatrix_270m_id.dat: card file list says "175 KB"; actual LFS size 945,856 B (923.7 KiB) — MISMATCH (~5.4x). (File itself not downloaded; size from hf-tree.json LFS record.)

## 2. GGUF census (census051.py = audit-050 parser; gguf-census-*.json, census-*.log)
All 3 files: 236 tensors, total elements 268,098,176 (= HF API gguf.total; identical to upstream Gemma-3-270M-IT Q8_0 census in audit-036).
- "270M" claim: 268.10M actual, -0.70% — rounding, SUPPORTED as a label.
- Vocab: token_embd.weight dims [640, 262144] in all 3 files → vocab 262,144. Card claims "exact 256,000-token vocabulary" — MISMATCH (262,144 ≠ 256,000). Akal-1B embd is [1152, 262144] (audit-048 census) → the sharing claim itself is TRUE, the number is wrong (both are 262,144).
- No separate output.weight (tied embedding). Metadata: gemma3, context_length 32,768, embedding 640, blocks 18, ff 2048, heads 4 / kv 1, key_length 256, sliding_window 512. general.name still "Gemma 3 270m It", size_label "270M" — upstream metadata untouched.
- imatrix provenance present in all 3: quantize.imatrix.file=imatrix_270m_id.dat, dataset=calib_nano_id.txt, 126 entries / 9 chunks.
- Tensor types: Q4_0 file {F32 109, Q4_0 124, Q4_1 2, Q8_0 1(embd)} file_type 2; Q4_K_M {F32 109, Q8_0 10, Q5_0 81, Q4_K 27, Q6_K 9} file_type 15; Q8_0 {F32 109, Q8_0 127} file_type 7.
- llama-bench tensor payload (model_size): Q4_0 235,047,424 B; Q4_K_M 246,587,904 B; Q8_0 285,018,624 B (Q8_0 payload identical to upstream Gemma Q8_0 in audit-036).

## 3. Speed — llama.cpp b12934 (audit-046 binaries), this VM (AMD EPYC 9D25 shared vCPU, ~1.5 CPU quota; NOT head-to-head vs card's dedicated i5-8250U)
llama-bench pp512/tg128, 3 reps each (bench-*.json):
- t=4: Q4_0 pp 375.72±67.82 / tg 30.78±4.13; Q4_K_M pp 213.98±15.19 / tg 30.40±4.16; Q8_0 pp 243.15±33.33 / tg 27.52±1.46
- t=2: Q4_0 pp 565.48±30.21 / tg 54.24±3.77; Q4_K_M pp 315.56±11.37 / tg 47.61±2.72; Q8_0 pp 318.29±23.17 / tg 48.37±0.73
- Q4_0-vs-Q4_K_M tg128 gap: t2 +13.9% (54.24/47.61), t4 +1.3% (30.78/30.40). Card claims +69.5% — NOT reproduced in this environment (direction matches at t2, magnitude far smaller; under quota the gap nearly vanishes).
- Card's standalone absolutes (pp 626–693, tg 57–97 on i5) are above all our values, as expected under throttling — non-reproduction, not refutation.
- TTFT: NOT measured (llama-bench does not report TTFT). Card header range 68–91 ms vs its own table: Q4_K_M median TTFT 91.2 ms — marginally outside the header range (internal inconsistency, minor).

## 4. Peak RSS (rss.py, VmHWM sampling + rusage; rss-q4km-c2048.*, rss-gen-id.json)
llama-cli Q4_K_M, ctx 2048, t=4, 64 tokens: sampled peak 357,248 KiB = 348.9 MiB = 365.9 MB decimal (rusage 356,712 KiB agrees).
Card claim 328.6 MB: EXCEEDED under both readings (+6.2% even treating both as MiB; card's context size for the RSS figure is not stated — ours is c2048, stated). Sanity: tensor payload 235.1 MiB + KV f16 at c2048 (18 layers x 1 kv-head x 256 dim x K/V x 2B = 18 KiB/token -> 36 MiB) = 271 MiB before runtime overhead.

## 5. Perplexity (llama-perplexity, own Indonesian text ppl-id-text.txt from audit-048, 527 tokens, c256, t4)
- Q8_0 34.86 ± 8.59; Q4_K_M 38.09 ± 9.43; Q4_0 40.41 ± 9.02 (ppl-*.err)
- Ordering Q8_0 < Q4_K_M < Q4_0 MATCHES the card's ordering. Gaps do not: card Q4_0 is +29.2% above Q4_K_M (36.78 vs 28.47); ours +6.1%. Absolute values NOT comparable — card's Indonesian PPL dataset is undisclosed, so card PPL values themselves are UNVERIFIABLE.

## 6. Speculative decoding (target downloaded & verified; spec-q4_0.out, spec-baseline.out)
- akal-1b-steered-q4_k_m.gguf EXISTS in akal-lm/Akal-1B-GGUF (commit 6c556992…, same as audit-048): 806,058,752 B, SHA-256 b5089ad8…4882 == HF LFS oid ✓ (hf-tree-1b.json).
- b12934 release has no llama-speculative binary; used llama-cli -md with the card's exact flags (--spec-type draft-simple, n-max 3, n-min 1, p-min 0.75, t4, c2048, temp 0) and the card's own SOP-extraction prompt, 128 tokens.
- Result: with Q4_0 draft 7.7 tok/s vs steered-alone baseline 9.0 tok/s (same prompt, same settings) — speculative was SLOWER (-14%) in this throttled VM, single prompt/single run. Card claims +22.4% mean on i5 — NOT reproduced here (environment differs; not a refutation of the i5 numbers).
- Acceptance rate: llama-cli in this build prints no draft-acceptance counter -> card's 87.69% is UNMEASURED.
- Output JSON block was identical between draft and baseline runs (consistent with distribution preservation on this sample).

## 7. Generation sanity (temp 0, seed 42, t4, c2048, 64 tokens)
- Q4_K_M Indonesian sky prompt (rss-q4km-c2048.out): fluent Indonesian form but factually wrong content (attributes blue sky to "kuning/klor" — nonsense). 
- Q8_0 same prompt (gen-q8_0-id.out): fluent form, also wrong ("kuningan atmosfer").
- Q4_0 English prompt (gen-q4_0-en.out): structured list, superficially plausible, scientifically wrong.
Consistent with the card's own "not a standalone conversational knowledge engine" disclaimer.

## 8. Card internal arithmetic (recomputed from card-README.md)
- 96.65/57.01 = 1.6953 -> "+69.5%" ✓. Spec table: 29.23/23.88 = 1.2241 -> +22.4% ✓; RAG 30.67/22.08 = 1.3890 -> +38.9% ✓; JSON 32.06/26.53 = 1.2084 -> +20.8% ✓. All internal ratios consistent.
- Suspicious identity: standalone table's Gemma-3-270M-IT Q4_K_M row lists disk 241.4 MB and peak RAM 328.6 MB — identical to 0.1 MB to the Akal Q4_K_M row (same base/size makes disk equality expected; RAM equality to 0.1 MB suggests the baseline row was not independently measured, or values were copied).
- Edge Task Acc (66.67% / 33.33%): task set undisclosed -> UNVERIFIABLE.

## 9. Prior-research check (web search, 2026-12-06)
Searches "Akal-Nano-270M GGUF independent benchmark verification" and "\"Akal-Nano\" akal-lm review test speculative decoding" found NO independent measured verification of Akal-Nano-270M. Only the HF card itself, the Akal-1B card, an HF//RADAR auto-summary of Akal-1B (states figures come from the author's own preprint, not independent evaluation), and a socket.dev mirror. This audit is, to our knowledge, the first independent file-and-measurement check of this model.
