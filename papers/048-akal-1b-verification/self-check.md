# Paper 048 self fact-check (separate pass, 2026-12-05)

Every number in paper-048-akal-1b-verification.md re-verified against evidence files:

| Draft claim | Evidence | Result |
|---|---|---|
| File 806,058,752 bytes / 806.06 MB / 768.72 MiB | stat + hf-tree.json size; python conversion | OK |
| SHA256 f2f56747… matches LFS oid | sha256.txt vs hf-tree.json lfs.oid | OK (full value in evidence-notes) |
| Card says 762 MB; diff 44 MB / 5.8% | card-README.md table row; 806.06−762=44.06; 44.06/762=5.78% | OK |
| 340 tensors, total 999,885,952 | gguf-census.json | OK |
| Q5_0 456,228,864; Q8_0 305,823,744 elements | gguf-census.json tensor_type_elements | OK |
| imatrix_steered_v2_id.dat, 137 chunks | gguf-census.json metadata | OK |
| Metadata languages ['en'] only | gguf-census.json metadata general.languages | OK |
| pp512 40.54±0.37, tg128 9.03±0.38 (t4, 3 reps) | bench-pp512-tg128-t4.json avg_ts/stddev_ts | OK |
| RSS ctx2048 948.5 MiB = 994.6 MB; ctx4096 956.6 MiB = 1,003.1 MB | rss-cli.json (971,276 KiB), rss-cli-c4096.json (979,604 KiB); ×1024/1e6 conversions recomputed | OK |
| Indonesian/English generation content, "Rayapan" wording | gen-id.out, gen-en.out verbatim | OK |
| PPL 9.2766 ± 1.51365 on own Indonesian text (>512 tokens), ctx 256 | ppl-id.err Final estimate; logged token count 500 before final paragraph, successful run implies ≥512 | CORRECTED in draft (see below) |
| Gemma row: decode 21.7–28.1, prefill 84–100, PPL 11.66, 768 MB | card-README.md table | OK |
| Decode midpoints 24.7 vs 24.9; prefill low ratio 62/84=0.74 (−26%) | recomputed | OK |
| WiTi decode ratio 2.28–4.12×, midpoint 3.07×; RAM (3192−938)/3192=70.6% | recomputed from card table | OK |
| PPL improvement (11.66−11.20)/11.66=3.9% | recomputed | OK |
| Llama-3.2 row decode 27.4, PPL 9.26 | card-README.md table | OK |
| TTFT unmeasured; card PPL unmeasured | method limits stated | OK |
| Prior research: no independent verification; RADAR quote | browser search results 2026-12-05 | OK |

Correction made during this pass:
1. PPL text token count: the draft originally said "527トークン", but the only logged token count was 500 (before the final paragraph was appended); the exact final count is unverified (only bounded below: the successful ctx-256 run requires ≥512 tokens). Draft Ch.3 edited to "llama-perplexityの要件を満たす512トークン超" and the table row above corrected to match.
