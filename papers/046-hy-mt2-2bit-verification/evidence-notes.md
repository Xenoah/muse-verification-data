# Paper 046 evidence notes — Arm Hy-MT2-1.8B 2-bit (Q2_0C) claim verification

## Target
- Repo: Arm/hy-mt2-1-8b-2bit-translation-gguf (HF), commit sha 9e45b9e53910ac9631125b0117d3a2c3156be0b3, lastModified 2026-10-24
- Primary source: card-README.md (8,128 bytes, saved from HF raw at repo main), metadata.yaml, hy_mt2_1_8b_manifest.json, benchmark YAMLs (vivo-x300 / vivo-x300-baseline)
- Baseline: tencent/Hy-MT2-1.8B-GGUF Hy-MT2-1.8B-Q8_0.gguf (repo sha 6c541cd9ceb0f6ae60efb2c29fb597a498203db1)
- Base model: tencent/Hy-MT2-1.8B (Tencent Hunyuan), license Apache-2.0 (card front-matter)

## Claims on the card
1. Model size: Q2_0C package 629.86 MiB vs Q8_0 baseline 1820.11 MiB = 2.89x smaller
2. Vivo X300, 1 Arm CPU core, llama.cpp + KleidiAI, fixed EN->ZH prompt, max 64 gen tokens, 5 warmup + 30 fresh-process runs, 60 s pauses, screen on:
   - Prefill latency p50: 223.0 ms vs 309.5 ms = 1.39x faster
   - Decode throughput p50: 49.60 tok/s vs 25.06 tok/s = 1.98x faster
   - Average memory: 1088.24 MiB vs 2891.52 MiB = 62.36% lower
   - Peak memory: 1512.55 MiB vs 3796.88 MiB = 60.16% lower
3. Quantization structure: main weights Q2_0C (proposed 2-bit per-channel type from llama.cpp PR #19357, SEQ levels -1.5/-0.5/+0.5/+1.5); token embeddings Q8_0
4. Edge deployment: "capable of running efficiently on edge devices such as Raspberry Pi 5" (no Pi 5 measurement on the card)
5. Quality evaluation: explicitly "will be provided in a future update" (no quality claim)
6. Multilingual: ZH/EN/FR/ES/IT/JA/AR/HI and more; defaults EN->ZH; src/dst configurable at runtime via manifest

## Arithmetic re-check (all match the card)
- 1908528192 / 660460608 = 2.88969 -> 2.89x OK
- Q8_0 file 1,908,528,192 bytes = 1820.114 MiB -> card 1820.11 OK
- 2-bit file 660,460,608 bytes = 629.864 MiB -> card 629.86 (truncation; rounding would give 629.86 too at 2dp: 629.864 -> 629.86 OK)
- 309.5/223.0 = 1.38789 -> 1.39x OK
- 49.60/25.06 = 1.97925 -> 1.98x OK
- (2891.52-1088.24)/2891.52 = 62.364% -> 62.36% OK
- (3796.88-1512.55)/3796.88 = 60.163% -> 60.16% OK
- Benchmark YAMLs in-repo carry the same numbers as the card table (ttft_ms 223.0 / tps 49.60 / peak 1512.55 / avg 1088.24; baseline 309.5 / 25.06 / 3796.88 / 2891.52) and the exact fixed prompt text.

## File verification
- 2-bit GGUF downloaded: exactly 660,460,608 bytes == HF API gguf.totalFileSize
- SHA256 54ee9340b21d2ec54f3dae3020f544084cf94a8a50a72ab6bd8d8e908311f89c == repo's own SHA256SUMS entry exactly
- Q8_0 baseline LFS: 1,908,528,192 bytes, sha256 5c3fe0b1408a5ceb0143184ef247b11b579c525f4b02b060e6c851bb76fef1a4 (HF blobs API)

## GGUF census (census046.py, own parser)
- 354 tensors; total elements 1,791,080,448 == HF gguf.total ("1.8B" label is the rounded total incl. embeddings)
- Types: F32 129 tensors / 141,312 elems (norms); Q8_0 exactly 1 tensor = token_embd.weight [2048 x 120818] 247,435,264 elems (tied: no separate output.weight); type_id 43 = 224 tensors / 1,543,503,872 elems (all blk.* weights) = the Q2_0C body
- Metadata: architecture hunyuan-dense, block_count 32, heads 16 / KV 4, key/value length 128, embedding 2048, FFN 6144, context_length 262144, file_type 42, name "V0_300_Qdq_Deploy"
- Effective bits for type-43 tensors: file bytes minus Q8_0 embd data (247,435,264 x 34/32 = 262,899,968 B) minus F32 data (565,248 B) minus header/alignment ~= 396.99 MB / 1,543,503,872 elems ~= 2.06 bpw — consistent with 2-bit weights + per-block/per-channel scales, not with a higher-bit format in disguise

## Runtime compatibility (key finding)
- Stock llama.cpp release b12818 (local, used in papers 034-045): FAILS to load — "tensor 'blk.0.attn_k_norm.weight' has offset 263174400, expected 263956736 / failed to read tensor data"
- Stock llama.cpp release b12934 (downloaded this run, newest checked): FAILS identically (same offsets)
- Interpretation: mainline ggml assigns type_id 43 a different block layout than this file uses; the file's type 43 is the PR #19357 int2/Q2_0C layout. The card itself calls Q2_0C a "proposed" type and cites a specific llama.cpp tree (e7c2cf1...) for the requantization. So the package does NOT run on current stock llama.cpp releases; it needs the PR branch / Arm ComputeFlow pinned runtime. The card's Get Started section routes users through ComputeFlow, not stock llama.cpp, which is consistent — but the front-matter "library_name: llama.cpp" and general framing can mislead.
- PR #19357: "ggml: add int2 quantization and kleidiai sme2 gemm/gemv kernels" by chaxu01; head 2af64dd00a6689a7bfaf69b4768a944d0ec6bade (refs/pull/19357/head exists; a merge ref also exists — merge-state to confirm in text carefully: presence of refs/pull/19357/merge only means a test merge was created, not that it merged)

## Prior-work check (2026-12-04, browser search EN)
- AccessAllGPT (2026-11-30) covered Arm's offline translation pipeline incl. this bundle but explicitly states it verified documentation access only, "not a completed installation or an offline execution trace" — no independent hands-on verification of this bundle's claims found.
- Arm also publishes a separate Q4_0 build of the same base (different repo, FLORES-200 83.14%, 34.02 tok/s on vivo X300, 4 threads) — different file/protocol, not a verification of the 2-bit bundle.
- No independent reproduction of the 49.60 tok/s / size / memory claims for THIS repo found in limited search.

## To do
- (superseded by the deeper section below)

## Runtime compatibility — deeper (enum renumbering)
- Built PR #19357 head (2af64dd00a6689a7bfaf69b4768a944d0ec6bade) from source in this VM (BUILD_EXIT=0, ~29 min on shared vCPU).
- PR head ggml.h: GGML_TYPE_Q2_0C = 40, GGML_TYPE_Q1_0 = 41, GGML_TYPE_Q2_0 = 42, GGML_TYPE_NVFP4 = 43. The shipped file's body tensors are type_id 43 — in BOTH current mainline (b12818/b12934) and current PR head, 43 means NVFP4, whose block layout differs -> both fail with the same offset-mismatch error (expected offsets differ: mainline 263,956,736; PR head 263,497,984; file actual 263,174,400).
- Block-layout identity check: PR Q2_0C block = 512 elems, 130 bytes (ggml_half scale + 128 B qs; QKQ2_0C=512). File type-43 data: all-but-last tensor = 388,710,400 bytes; predicted Q2_0C size for the same tensors = (1,543,503,872-12,582,912)/512*130 = 388,710,400 bytes — EXACT match. So the data layout IS Q2_0C; only the enum id differs (file written against an earlier PR revision where Q2_0C was numbered 43, before renumbering during review).
- Remap test (remap_type.py): copied the file, rewrote ONLY the 224 tensor-info type fields 43->40 (data section byte-identical), loaded with PR-head build: LOADS AND RUNS.
- Functional run (remapped copy, PR build, llama-cli, manifest prompt template, EN->ZH card YAML prompt, temp 0, seed 42, t1, c2048): output "人工智能正在改变人们交流、工作和获取信息的方式。高效的本地推理提高了隐私性，降低了延迟…" — faithful, fluent translation of the source's first sentences; no garbling observed in ~50 tokens before the run was stopped for time. (Default ctx 262144 OOM-killed the first attempt in this 7.9 GB VM — KV cache for the full advertised context does not fit alongside the model here; -c 2048 worked.)
- Interpretation: the weights are genuinely Q2_0C and functional, but as shipped the file is loadable only by a runtime whose enum matches the older numbering — in practice Arm's pinned ComputeFlow stack (card cites llama.cpp tree e7c2cf1 for the requantization). A stock llama.cpp user downloading the GGUF today cannot run it. This is a distribution/compatibility defect, not a weights defect.
- Small benches (p32/n16/r1/t1, PR build, both files): see bench-2bit-remap-small.json / bench-q8-pr-small.json. NOTE: x86 scalar Q2_0C path vs Arm KleidiAI SME2 — absolute numbers not comparable to Vivo X300; only the within-VM ratio is indicative, and even that is confounded by kernel maturity.

## Baseline Q8_0 census
- Downloaded exactly 1,908,528,192 bytes; SHA256 5c3fe0b1408a5ceb0143184ef247b11b579c525f4b02b060e6c851bb76fef1a4 == HF LFS. Same 354 tensors / 1,791,080,448 elems; 225 weight tensors all Q8_0, 129 F32. Clean same-model baseline.
