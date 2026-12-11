# Paper 035 self fact-check (separate pass, 2026-11-28, before GPT review)

Re-verified from raw evidence (gguf-metadata.json, upstream-load.log, gguf.sha256.txt, HF API values, primary-source files):
- File size 5,990,551,040 B and SHA256 ed353d2632c406be9ca2022b35e4c13049d6f8f7390b1c1bb61d6a7d6b971860 match HF API size and LFS oid exactly. PASS.
- total_elements 6,775,272,608; n_tensors 989; block_count 36; layer_types M=29/V=7 (counted programmatically); expert_count 256 / used 6 / shared 1; embedding 1,536. All match draft. PASS.
- context_length 100,000 and sliding_window 32,768 read directly from metadata JSON. PASS.
- Derived: 5,990,551,040 B = 5.58 GiB; 8 GiB headroom 8,589,934,592 − 5,990,551,040 = 2,599,383,552 B = 2.42 GiB; BF16 13,594,188,096 − 8,589,934,592 = 5,004,253,504 B ≈ 5.0 GB over. Recomputed programmatically. PASS.
- Upstream load failure: upstream-load.log contains "unknown model architecture: 'olala'", exit code 1 recorded at run time. PASS.
- Vendor-claim quotations checked against press.txt / model-card.md / gguf-card.md local copies (50 tok/s with no CPU named; Mac M5 llama-bench q8 60 / q6 72 / q5 44; PyTorch path ~6 tok/s on 64-core; CO2 table row "PC with 8 GB of RAM and no GPU — 65 (est.)" is g CO2e per million tokens). PASS.
- Prior-work figures (OpenWitness 25–27 tok/s at 16 threads under load; CArouter GB10 71 tok/s) are attributed as published-article descriptions, explicitly not re-verified from raw logs, and the draft says so in Ch.7. PASS.
- Unmeasured items (speed, peak RSS, quality, 68.0 average) are stated as unmeasured in abstract, Ch.4.5, Ch.6 item 4, and Ch.7, with the reason (fork build stopped by execution-risk check; user approval would unlock a follow-up measurement). No fabricated measurement anywhere. PASS.
- Email-pattern hits in draft: 0. Disclaimer block present; chapter headings use 第X章 form. PASS.
Result: PASS (self-check).
