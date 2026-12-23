# Paper 060 self-check (2026-12-12, separate pass from writing)
All cited numbers recomputed from raw evidence:
- Census totals: F16/Q8 both 80,239,680 elements, 182 tensors (census-f16.json, census-q8.json) — matches paper.
- Embedding share 9,437,184/80,239,680 = 11.76% — matches.
- Sizes: 161,092,032 B = 161.09 MB; 85,889,472 B = 85.89 MB — matches card 161.1/85.9 at 1dp.
- SHA256 of all 3 downloaded files == HF LFS oids (sha256-downloaded.txt vs hf-tree.json / hf-tree-base.json).
- avg5 recompute: 42.12 / 39.64 / 41.06 / 49.92 vs card 42.1 / 39.6 / 41.0 / 49.9 — paper states GPT-2 row 0.1 low vs rounding; correct.
- GGUF load failure reproduced again for this check on both files (gguf-load-q8.log, gguf-load-f16.log), same error string.
- Arith probe: content 9/20, format 0/20 (hf-arith-probe.json, rescored with format/content separated).
- transformers n_params 80,239,680; peak RSS 665.6 MiB; universe probe 26.91s/160tok (~5.9 tok/s with quantum 28.4s) — matches.
- No personal email addresses in paper/evidence (grep for '@' outside HF URLs: none in paper body).
Result: PASS.
