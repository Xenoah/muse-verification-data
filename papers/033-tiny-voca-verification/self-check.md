# Paper 033 self-check (2026-11-27)
- Aggregates recomputed from raw JSON: v1 matched stored aggregates; v2 (bench-results-v2.json) aggregates recomputed in the GPT round-2 review and matched (29.15 / 27.79 / 13.34; totals 68.896 s).
- Parameter breakdown sum recomputed: 4,537,291. float32 estimate 18,149,164 bytes vs pt file 18,209,221 bytes (diff 60,057).
- SHA256 of downloaded model.onnx and tiny-voca.pt matched the model card values exactly.
- WER recomputed from wer-results.json rows: all-16 = 0.0391, excluding numeric sentence = 0.0357 (16 rows present).
- Peak amplitude max across runs: 0.985 (no clip above 1.0 in this sample).
- Draft checks: disclaimer block present, 第X章 headings (7 chapters), no email-pattern strings (0 hits), no personal email, no ToS-gray automation details.
- Defect found and fixed during this pass: v1 timing included phonemization; corrected by v2 re-measurement and full number replacement (see gpt-review-record.md).
