# Paper 036 self-check (separate pass, 2026-11-29)
- Recomputed all derived values from raw evidence: total-embedding = 100,326,016 ✓; embedding share 62.6% ✓; 167.77M vs 170M = -1.3% ✓; 268.1M vs 270M = -0.7% ✓; file 291,545,600 B = 278.0 MiB ✓; IFEval 20/60=33.33, 36/93=38.71, 21/60=35.00, 37/93=39.78 ✓; 38.71/51.2=75.6% ✓; 79.57/38.71=2.06 ✓.
- Per-type counts in draft re-read from ifeval-results.json: title 3/3, capital_word_frequency 2/2, json_format 5/6, no_comma 5/7, zero types (repeat_prompt 0/4, two_responses 0/3, english_capital 0/3, keywords:frequency 0/6, letter_frequency 0/5, response_language 0/3, number_paragraphs 0/3, number_placeholders 0/1) ✓.
- Bench values re-read from bench-results.json ✓. RSS values from rss-ctx4096.json / rss-ctx32768.json ✓. SHA256 string copied from gguf.sha256.txt and matches HF LFS oid in gguf-repo-blobs.json ✓.
- Claim/evidence balance: IFEval gap is explicitly NOT claimed as falsification (subset, Q8_0, greedy, undisclosed vendor conditions stated in abstract, results, discussion, limitations). Battery claim marked not verified with reason. QAT-vs-Q8_0 limitation stated.
- Format: disclaimer block present; chapters 第1章–第7章; no email-address patterns (regex scan: none); no third-party figures (fig1 built only from own census/bench data); draft 5,810 chars.
- Result: PASS (self-check). Proceeding to ChatGPT review.
