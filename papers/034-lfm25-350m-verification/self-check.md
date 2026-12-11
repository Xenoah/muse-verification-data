# Paper 034 self-check (separate pass, 2026-11-28)
- GGUF size 229,312,224 bytes and SHA256 7e6f7264…a6aed4 re-read from file/gguf.sha256.txt: match draft.
- Tensor total 354,483,968, block_count 16, vocab 65,536, GGUF context 128,000: re-read from gguf-metadata.json: match.
- Bench values (t1/t2/t4 pp & tg) re-read from bench-t*.json via bench-results.json: match. Derived 69.47/313 = 22.19% → draft 22.2% ✓.
- Memory 447.2 / 784.3 / 1,904.8 MB re-read from rss-ctx4096.json / rss-ctx32768.json / rss-default.json: match.
- IFEval: aggregates recomputed from ifeval-results.json: strict prompt 70.00 (42/60), strict inst 79.57 (74/93), loose prompt 73.33 (44/60), loose inst 81.72 (76/93): match. Per-type claims (JSON 6/6, no_comma 7/7, lowercase 6/6, repeat_prompt 0/4, letter_frequency 0/5, response_language 0/3) verified against per_type table. Capped responses 4/60 and total completion tokens 14,809 verified from ifeval-responses.jsonl.
- Email-pattern hits in draft: 0. No third-party text/figures copied; figure is own-data only.
- PASS.
