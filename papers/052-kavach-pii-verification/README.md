# 052 — Kavach-PII-270M-GGUF verification
Paper: paper-052-kavach-pii-verification.md (Japanese, note publication pending in the publish slot)
Target: inboxpraveen/Kavach-PII-270M-GGUF @ bda841d8c1d4d95c5809c8191ec49970bc4b9f4c
Evidence: evidence-notes.md, gguf-census-*.json, bench-*.json, probe-results.json, sha256.txt, fig1-card-vs-measured.png
Scripts: census052.py, probes.py, make_review.py; review: self-check.md, gpt-review-record.md (+ round raw/txt)
Model GGUF files themselves are NOT archived (re-downloadable; identity fixed by sha256.txt vs HF LFS oids).
All PII in probes is synthetic.
