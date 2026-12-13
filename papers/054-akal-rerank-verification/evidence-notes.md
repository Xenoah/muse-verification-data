# Paper 054 evidence notes — Akal-Rerank-GGUF verification
Date: 2026-12-08 (JST). Target: akal-lm/Akal-Rerank-GGUF, HF commit d9cd3a1355d67d28116f36ed4ddc2020e236ced4.
Primary sources: card-README.md (repo README at that commit), Akal_Vol3 preprint PDF (preprint.txt), HF API meta/tree (hf-api-meta.json, hf-tree.json).
Prior-work check (2026-12-08): web search for independent verification of Akal-Rerank found none; only an HF-radar summary of the sibling Akal-1B noting its figures are the author's own, not an independent evaluation.

## File identity (downloaded 2026-12-08, sha256.txt)
- akal-rerank-indo-q4_k_m.gguf: 124,924,800 bytes; SHA256 81e11565919192385e3b4babbe23b3d7142f9ae061fbad51d8fe89649fd40ca3 = HF LFS. = 119.14 MiB / 124.92 MB.
- akal-rerank-indo-q8_0.gguf: 132,583,072 bytes; SHA256 d32edc1f5e5a640ad57a74358d7fdf7a7f14a575a98d395c0fc93fd15ac73932 = HF LFS. = 126.44 MiB / 132.58 MB.
- imatrix_rerank_indo_id.dat: 356,256 bytes; SHA256 matches LFS. = 347.9 KiB / 356.3 KB. Card lists "348 KB".
- Card labels sizes "119 MB"/"119.1 MB" (Q4) and "126 MB"/"126.4 MB" (Q8): these match MiB, not decimal MB (actual decimal is +4.9%).

## GGUF census (census054.py; gguf-census-*.json)
- Both files: 201 tensors, total elements 117,640,321 → "118M parameters" supported; general.size_label = "118M".
- Architecture metadata: bert, block_count 12, embedding_length 384, context_length 512, vocab (token_embd dims) 250,002 x 384. Matches card "12-layer XLM-RoBERTa, 118M".
- Embedding tensor token_embd.weight = 96,000,768 elements = 81.61% of all elements, stored Q8_0 in BOTH files.
- Q4_K_M file tensor types (elements): Q8_0 96,885,504 (embedding + others), Q5_0 13,418,496, Q6_K 3,538,944, Q4_K 3,538,944, F32 258,049, F16 384. Only 6 tensors / 3.0% of elements are Q4_K type.
- Q4 file carries imatrix metadata: quantize.imatrix.file = imatrix_rerank_indo_id.dat, dataset rerank_calib_id.txt, chunks 18, entries 72. Q8 file has no imatrix metadata.

## Derived arithmetic
- FP32 size implied by element count: 117,640,321 x 4 B = 470,561,284 B = 448.76 MiB / 470.56 MB. Card's FP32 "448.8 MB" is again MiB.
- Disk reduction Q4 vs that FP32 size: 1 - 124,924,800/470,561,284 = 73.45% → card's 73.5% holds (ratio is unit-consistent because both sides are MiB-labelled).
- Card internal RAM figures differ by section: abstract "550 MB vs 1,209 MB" (reduction 54.5% if computed), benchmark table 1 Q4 peak 550.3 MB, MIRACL table Q4 556.8 MB vs FP32 1,208.7 MB (reduction 53.94% = the preprint's 53.9%). The 53.9% figure traces to the MIRACL table, not the abstract's rounded pair.

## Probe (probe054.py; llama-server b12934, --reranking --pooling rank, c512, t4, this VM; probe-corpus.json: own 12 Indonesian docs, 8 answerable + 4 unanswerable queries; probe-results.json, probe-analysis.json)
- Hit@1 (argmax over all 12 docs): Q4 8/8, Q8 8/8. Includes the near-duplicate kasur-merah/kasur-putih pair, resolved correctly.
- Abstention separation: max score for answerable queries all positive (Q4 min +2.52), for unanswerable all negative (Q4 max -7.18). AUROC of max-score (answerable vs unanswerable) = 1.000 for both Q4 and Q8 on this probe (n=12 queries; direction only, cannot verify 99.85%).
- Threshold tau=4.48 (card's Q4 abstention threshold): unanswerable 0/4 at or above tau, but answerable 1/8 below tau — the UU PDP reporting-deadline query (the card's own usage-example query type) scored max 2.52 (Q4) / 2.89 (Q8), so applying tau=4.48 would abstain on a correctly top-ranked answerable query in this probe.
- Q4 vs Q8 logit agreement: Pearson r = 0.999534 over 144 query-doc pairs; Top-1 agreement 11/12 queries. (This is Q4-vs-Q8, NOT vs FP32; card's Pearson 0.999301/0.999962 are vs FP32 and remain unverified directly.)
- Latency: mean per query over 12 docs 0.766 s (Q4) / 0.736 s (Q8) → per candidate 63.8 ms / 61.3 ms. Card claims ~50-60 ms per candidate on i5-8250U; ours is slightly above on shared vCPU, same order.
- Peak RSS (server VmHWM, c512, after 12 rerank queries): Q4 277.4 MiB, Q8 280.0 MiB — below card's 550.3 MB table value, but runtime/config differ (server, c512), so the card's exact RAM values are UNVERIFIED; the "<600 MB" scale is consistent.
- Server load (cold start proxy): 2.55 s (Q4) / 2.52 s (Q8) to health-ready. Card's CLI cold-start 2.21 s is same order; the 3.35x ratio vs PyTorch (7.41 s) is UNVERIFIED (PyTorch base not run).

## Unverified (stated as such in the paper)
- All FP32-comparison values (Pearson vs FP32, Top-1 agreement vs FP32, PyTorch RAM 942.6/1,208.7 MB, cold-start 7.41 s): base PyTorch model not run in this run.
- Benchmark tables (65 docs/67 queries; MIRACL-id 150 queries x Top-20): datasets not public in the repo; Hit@1 100%, AUROC 99.85%, MIRACL gains +8.0/+8.67 pt not directly reproducible. Own probe is a small directional substitute (12 docs / 12 queries).
- Throughput 1,255/1,351 tok/s (MIRACL table): not measured (our latency is per-candidate wall time, not comparable directly).
