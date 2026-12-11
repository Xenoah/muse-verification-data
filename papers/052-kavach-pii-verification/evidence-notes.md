# Paper 052 evidence notes — Kavach-PII-270M-GGUF verification (2026-12-07 JST)

Target: inboxpraveen/Kavach-PII-270M-GGUF, commit bda841d8c1d4d95c5809c8191ec49970bc4b9f4c (HF API sha; lastModified 2026-11-16; downloads 1,552 at fetch). Card saved verbatim: card-README.md (10,534 B). HF API meta: hf-api-meta.json; tree with LFS: hf-tree.json. Machine-readable results shipped in repo: quantisation-results.json (downloaded verbatim). Extraction helper shipped in repo: kavach_extract.py (596 lines, downloaded verbatim; contains NO personal email; card contains none either in the GGUF repo — checked).

## 1. File identity (sha256.txt, hf-tree.json)
Downloaded 3 of 9 GGUFs at the pinned commit; SHA-256 == HF LFS oid for all 3:
- Q4_K_M: 261,317,664 B, sha b1eaa2c7…a787 ✓
- Q2_K: 245,281,824 B, sha 85f53a48…ea8 ✓
- Q4_K_M-emb_q4_0: 177,431,584 B, sha f9d0fc6b…d2be ✓
All 9 file sizes from hf-tree.json. Card size table ("249 / 286 / 278 / 256 / 526 / 169 / 196 / 239 / 234 MB"): every value matches the MiB conversion (e.g. Q4_K_M 261,317,664 B = 249.21 MiB; decimal MB = 261.3). Same for quantisation-results.json file_mb (525.5 for F16 = MiB). Verdict: numbers are MiB values labelled MB — identical pattern to paper 051.

## 2. GGUF census (census052.py = audit-051 parser; gguf-census-*.json)
All 3 files: 236 tensors, total elements 268,098,176 (= HF API gguf.total). size_label "268M"; general.name "Merged Fp16" (upstream-style metadata). Metadata: gemma3, context_length 32,768, embedding 640, blocks 18.
- "270M" claim: 268.10M actual — SUPPORTED as rounding.
- Embedding: token_embd.weight [640, 262144] = 167,772,160 elements = 62.58% of total. Card claims 63% (262,144 x 640 = 168M of 268M) — SUPPORTED (62.58% rounds to 63%).
- Q4_K_M tensor types {F32 109, Q8_0 10, Q5_0 81, Q4_K 27, Q6_K 9}: embedding is Q8_0 — confirms "llama.cpp keeps embeddings at high precision by default".
- Q2_K tensor types {F32 109, Q8_0 1 (embd), Q4_0 72, Q3_K 36, Q5_0 18}: the file contains ZERO Q2_K-type tensors. The nominal Q2_K build is in fact a Q4_0/Q3_K/Q5_0 mix plus Q8_0 embedding — the card's fallback explanation (640 not divisible by 256) is consistent with the actual type census.
- emb_q4_0 file: embedding is Q4_0 (type 2) — confirms the -emb_ workaround; other tensors match Q4_K_M composition except one fewer Q8_0.
- Q2_K payload bpw: llama-bench model_size 230,552,064 B x 8 / 268,098,176 = 6.8796 ≈ 6.88 — card's "only reaches 6.88 bits per weight" is EXACTLY supported when read as tensor-payload bpw (whole-file bpw is 7.32).
- Q2_K file is 6.14% smaller than Q4_K_M file — card's "just 6% smaller" SUPPORTED.
- Q4_K_M / F16 file ratio: 0.4742 — card's "half the size" SUPPORTED (less than half).

## 3. Card internal arithmetic (recomputed from quantisation-results.json)
- F1 = 2PR/(P+R) recomputed for all 9 quants: matches card/json within 0.05 (Q8_0 89.25 vs 89.3; Q6_K 89.05 vs 89.0; others exact). Q4_K_M F1 89.2 == F16 89.2 internally consistent; Q4_K_M parse_fail = 0 in json — "zero parse failures" SUPPORTED as the author's own record.
- docs_per_s recomputed = docs/wall_s matches json for all 9 (8.19–9.15 range vs card's "8.2 to 9.2" — Q5_K_M-emb_q5_0 is 7.32 in the json, BELOW the card's stated 8.2–9.2 range; the card's range does not cover all 9 quants, only 8 of them. Minor internal inconsistency.)
- BUT: the 400-doc test set behind these numbers is the author's held-out set, not published. F1 values themselves are UNVERIFIABLE from public data.
- Author's own later correction (blog, updated 2026-09-29 / 2026-11-16): v2's original test set was missing roughly 1 in 10 gold values; on the rebuilt 4,577-doc test set the same v2 weights score 79.0 value-F1 (not 89.2). The GGUF card still carries the old-set numbers without this caveat. This is the author's own disclosure, primary source.

## 4. Functional probes (probes.py + probe-results.json; llama-server b12934, Q4_K_M, c4096, t4, temp 0, repo's own kavach_extract.py with a urllib generate adapter; all PII synthetic)
- card_example (the card's own usage example): 4/4 spans correct — PERSON Ananya Ramirez, DOB 03/07/1998, MEDICAL_RECORD_ID 4829-1137, PHONE +1-617-555-0142. Offsets exact, redaction correct.
- business_en (7 planted items): 6 correct labels (PERSON, ORGANIZATION, EMAIL, PHONE, CREDIT_DEBIT_CARD, CARD_EXPIRY) + 1 label error: the IPv4 address 192.168.4.21 was located correctly but labelled CARD_CVV instead of IP_ADDRESS.
- clean_doc (no PII): returned [] — zero false positives on this single document (n=1; does not estimate the card's 0.0% rate).
- japanese (4 planted items): 4/4 correct — PERSON 山田花子, PHONE 090-1234-5678, EMAIL, ADDRESS 東京都千代田区千代田1-1. Multilingual extraction works at least for this Japanese sample.
- transcript (timestamps + 2 items): 2/2 correct; neither [00:01:02] nor [00:01:20] was tagged as PII; redaction preserved the timestamps — consistent with the card's timestamp claim.
- Parse failures: 0 of 5 documents. Total wall time per doc on this throttled VM: 2.6–13.2 s (not comparable to the card's GPU docs/s).

## 5. Speed — llama.cpp b12934, this VM (shared vCPU, ~1.5 CPU quota; NOT head-to-head vs card's RTX 5060 Laptop GPU)
llama-bench pp512/tg128, 3 reps (bench-*.json):
- Q4_K_M: t2 pp 255.88±13.61 / tg 34.23±0.70; t4 pp 175.32±26.64 / tg 21.74±1.37
- Q2_K: t2 pp 310.33±27.47 / tg 38.62±1.27; t4 pp 200.88±35.21 / tg 21.86±0.76
- emb_q4_0: t2 pp 249.45±16.16 / tg 52.11±1.67; t4 pp 167.08±7.94 / tg 26.17±6.47
- Notable: on this CPU the emb_q4_0 build decodes FASTER than Q4_K_M (t2 tg +52%) despite the card positioning it only as the smallest option; Q2_K is barely faster than Q4_K_M at t4 (+0.6%) — consistent with the card's "low-bit quants are not worth it" thesis in direction.
- Card's 8.2–9.2 docs/s is a GPU (RTX 5060 Laptop, full offload) figure — UNVERIFIABLE here; not refuted.

## 6. Peak memory (llama-server Q4_K_M, c4096, CPU, after the 5 probe docs)
VmHWM 483,672 KiB = 472.3 MiB. Card claims peak RSS 1.9–2.5 GB for llama-server with full GPU offload on the author's machine (quantisation-results.json peak_rss_mb 1,968–2,482). Different runtime path (GPU offload host memory vs pure CPU) — the numbers are not directly comparable; what we can say: a pure-CPU llama-server at c4096 served extraction within ~0.47 GiB peak RSS in this VM, well under the card's stated range. Card range itself UNVERIFIED.

## 7. Labels and languages
- kavach_extract.py LABELS: 52 entries, all unique — "52 kinds of personal data" SUPPORTED exactly (the card's usage code lists the same 52).
- Languages: the claim is 29. The GGUF card's frontmatter language list contains 26 codes (en hi ta te bn mr gu kn ml pa ur ar zh ja ko ru tr vi id es fr de it pt nl pl). The remaining 3 are not identified in this repository (the main model card may define them; not checked here). Verdict: 29-language claim NOT fully substantiated inside the GGUF repo; functional confirmation in this run covers English and Japanese only.

## 8. Prior-research check (web search, 2026-12-07)
No independent measured verification of the GGUF quant claims was found. The author's blog is the primary source (and carries the v2 test-set correction above). HF//RADAR's page is an auto-generated summary restating the author's figures, not an independent evaluation. A similarly named "Kavach" policy-enforcement tool (KavachBench) is a different project by a different author — unrelated.
