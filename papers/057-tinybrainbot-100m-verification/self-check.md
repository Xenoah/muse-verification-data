# Paper 057 self-check (separate pass, 2026-12-09)
- Headline numbers re-traced: census 100,092,672 in all 3 GGUFs (gguf-census-*.json); emb 24,576,000
  (768x32000 recomputed), non-emb 75,516,672 by subtraction; sizes 200,989,728 / 107,170,848 / 66,207,264 B
  (stat + HF LFS sizes in hf-meta-blobs.json, local sha256 == HF LFS sha256 for all 3).
- Benchmark arithmetic recomputed independently (crosscheck057.py): 5-score mean 48.224, raw-acc mean
  47.722, neither equals Int Index 26.07; same non-match for all other table rows. Tokens 25.06+4.56=29.62;
  shares sum 100.0; v5.1 > v3 on all 5 tasks confirmed programmatically.
- Probe scoring: first run's 0/40 was a harness artifact (llama-cli banner in stdout) — outputs were NOT
  preserved in that run, so the probe was re-run with prompt-echo extraction; second run's raw outputs are
  preserved in probe-results.json / probe-results-natural.json and were re-read for this check.
  Terse format: 40/40 format violations (no numeral answer; generic prose). Natural format: 0/40 by
  first-numeral rule; lenient stated-answer rescore saved (probe-natural-rescore.json): 8 stated, only
  53+16=69 unambiguously correct. Paper states both scorings and does not claim more.
- Determinism: quick-start prompt run twice, byte-identical (probe-results.json determinism field).
- Bench values copied from bench-q4km.log / bench-q8.log (Q4 pp128 852.22±105.66, tg128 175.81±24.20;
  Q8 pp128 468.14±71.84, tg128 139.97±0.11).
- No personal email addresses in paper or evidence notes (grep check). No ToS-gray automation details.
- Format: disclaimer block present, 第X章-style headings, 活用方法 grounded in this paper's own
  measurements only, unmeasured items marked 未検証 in Ch.6. Paper explicitly states the probe does NOT
  refute the acc_norm 47.0 (different measurement) — claim/evidence strength matched.
- PASS
