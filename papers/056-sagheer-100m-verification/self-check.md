# Paper 056 self-check (separate pass, 2026-12-09)
- All headline numbers re-traced to raw evidence: census 99,857,728 (gguf-census-F16/Q8.json, both files);
  sizes 200,927,040 / 107,338,560 B (stat + HF LFS sizes in hf-meta-blobs.json); Q8/F16 ratio 53.42% recomputed.
- Benchmark: benchmark_scores.json averages recomputed for all 7 models (crosscheck.py, diff 0.0000);
  raw lm-eval values matched scores.json to 4 decimals for sagheer/supra/gpt2/smollm2 (crosscheck2.log);
  MMLU overall entry 0.256659 x 14,042 samples -> 25.7.
- Generation: probe-results.json re-read; exact matches 4/6 F16, Q8 outputs identical to F16 on 6/6;
  determinism rerun reproduced divergent outputs (determinism.log).
- Arithmetic scoring bug found and fixed in this pass: initial parser took the first numeral (operand) and
  scored 0/50; re-parse after "=" on the preserved raw outputs gives 46/50 (add 20/20, sub 7/10, mul 14/15,
  div 5/5; misses listed). Paper uses the corrected values only.
- Structure values cross-checked config.json vs GGUF metadata vs card table: all equal.
- No personal email addresses in paper or evidence notes (grep check, 0 hits). No ToS-gray automation details.
- Format: disclaimer block present, 第X章-style headings (## 第N章), 活用方法 chapter grounded in this
  paper's own measurements only. Unmeasured items explicitly marked 未検証 in Ch.6.
- PASS
Addendum: after GPT round 1, remaining 3 lm-eval raw files verified (all 7 models now literal);
safetensors census added; Transformers float32 rerun performed — conclusions updated in draft Ch.2/3/4/6 and abstract.
