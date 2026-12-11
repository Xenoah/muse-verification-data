# Self-check — paper 046 (separate pass from drafting)

Re-verified against raw evidence on 2026-12-04:
- File sizes: 660,460,608 B (2-bit) and 1,908,528,192 B (Q8_0) from ls + HF blobs API; MiB conversions 629.864 / 1820.114 recomputed — draft values OK.
- Ratio 2.8897, prefill 1.38789, decode 1.97925, avg-mem reduction 62.364%, peak 60.163% — recomputed in python, draft rounding OK.
- SHA256: 2-bit matches repo SHA256SUMS (grep-verified); Q8_0 matches HF LFS sha256 from blobs API (sha256sum output compared).
- Census: 354 tensors / 1,791,080,448 elems both files (census046.py outputs gguf-census-2bit.json, gguf-census-q8.json). Q8_0 count in 2-bit file = 1 tensor = token_embd.weight [2048x120818] = 247,435,264 elems. Type-43 tensors = 224 / 1,543,503,872 elems.
- Q2_0C block identity: (1,543,503,872-12,582,912)/512*130 = 388,710,400 == measured data bytes for the same tensors (offset differences). Exact.
- Load failures: b12818 err (expected 263,956,736), b12934 err (same), PR-head cli err (expected 263,497,984), file actual offset 263,174,400 — all from saved .err logs.
- Enum values: PR ggml.h lines: Q2_0C=40, Q1_0=41, Q2_0=42, NVFP4=43 — read directly from the built source.
- Remap: remap_type.py patched exactly 224 tensors; data section untouched (script writes only 4-byte type fields in tensor-info region).
- Translation output: cli-2bit-enzh.out tail matches draft quote (stopped mid-sentence at "降低了延迟" — draft uses "…" correctly).
- Bench: bench-2bit-remap-small.json (pp 0.56 / tg 0.55), bench-q8-pr-small.json (pp 12.81 / tg 6.39), both PR build t1 p32/n16/r1. Draft says decode "約12分の1": 0.55/6.39 = 1/11.6 — OK.
- OOM at default ctx: first cli attempt OOM-killed (oomKills=2 reported by runtime); -c 2048 run succeeded. Draft statement OK.
- No personal email addresses in draft/evidence. No ToS-gray automation details. Price: free (default).
- Claims NOT verified and stated as such: Vivo X300 absolute values, Pi 5 operation, translation quality (card makes no quality claim).
PASS.
