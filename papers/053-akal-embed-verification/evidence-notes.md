# Paper 053 evidence notes — Akal-Embed-GGUF verification (2026-12-07 JST)

Target: akal-lm/Akal-Embed-GGUF, commit 9675e9cfe38136241333f76af1dee63b955b7ad7 (HF API sha; lastModified 2026-11-16; downloads 434 at fetch). Card saved verbatim at pinned commit: card-README.md (8,224 B). HF API meta: hf-api-meta.json; tree with LFS: hf-tree.json. Preprint PDF (author's own, in-repo): preprint.pdf / preprint.txt (pdftotext -layout). NOTE: card contains the developer's personal email address — redacted in all public-facing text of this paper (not reproduced).

## 1. File identity (sha256.txt, hf-tree.json)
All 3 GGUFs + imatrix + PDF downloaded at pinned commit; SHA-256 == HF LFS oid for every file:
- akal-embed-indo-q4_k_m.gguf: 124,837,728 B, sha 0e824654…0462 ✓
- akal-embed-indo-q8_0.gguf: 132,440,704 B, sha a57b14f5…9207 ✓
- akal-embed-e5-q4_k_m.gguf: 124,837,536 B, sha 901ae1f1…ac29 ✓
- imatrix_indo_e5_id.dat: 356,224 B = 347.9 KiB (card "348 KB" — matches KiB reading)
- Akal_Embed_RAG_Research_Paper.pdf: 1,226,381 B = 1.23 MB decimal (card "1.2 MB" approx. OK)
Card size claims are MiB values labelled MB (same pattern as papers 051/052):
- Q4_K_M "119.0 MB": actual 124.84 MB decimal / 119.06 MiB → MiB reading matches.
- Q8_0 "126.3 MB": actual 132.44 MB decimal / 126.31 MiB → MiB reading matches exactly.
- No LICENSE file in the repo tree; license apache-2.0 appears only in card metadata (cardData).

## 2. GGUF census (census053.py = audit-052 parser; gguf-census-*.json)
All 3 files: 197 tensors, total elements 117,505,920.
- "118M parameters": 117.51M actual — SUPPORTED as rounding (-0.42%).
- Metadata (all): architecture bert, embedding_length 384, context_length 512, block_count 12, head_count 12, feed_forward 1536, pooling_type 1 (mean). "384 dimensions" and "max 512 tokens" SUPPORTED by metadata.
- token_embd.weight [384, 250037] = 96,014,208 elements = 81.71% of all parameters (vocab 250,037).
- Metadata provenance: general.name "Multilingual E5 Small", general.basename "multilingual-e5", general.organization "Intfloat" in both indo files — the base architecture's identity remains in the file; the card's stated base is the fine-tune LazarusNLP/all-indo-e5-small-v4 (itself a multilingual-e5-small fine-tune; see §3).
- indo-Q4_K_M carries imatrix metadata: quantize.imatrix.file "imatrix_indo_e5_id.dat", dataset "embed_calib_id.txt", 72 entries / 5 chunks — the claimed Indonesian imatrix calibration is recorded in the file itself. e5-Q4_K_M records "imatrix_e5_id.dat" (same dataset name, 72/5). Q8_0 has no imatrix metadata.
- Tensor types Q4_K_M (both): F32 124, Q8_0 7, Q5_0 54, Q6_K 6, Q4_K 6 — a mixed K-quant layout; the token embedding itself stays Q8_0 in both Q4 files.
- indo vs e5 Q4 files: per-tensor SHA-256 comparison of raw tensor payloads — ALL 197 tensors differ. The two variants are genuinely different quantizations, not a re-upload.

## 3. Base model (HF API, LazarusNLP/all-indo-e5-small-v4, commit ac1d8e63…)
- safetensors total parameters: 117,653,760 (F32). model.safetensors: 470,637,416 B = 470.64 MB decimal = 448.83 MiB.
- GGUF total (117,505,920) is 147,840 fewer than the safetensors total. 147,840 = 384×385, exactly the size of a 384×384 pooler dense weight plus its 384 bias — consistent with the BERT pooler (unused under mean pooling) being dropped in conversion. Stated as an arithmetic match, not proven intent.
- Disk-size reduction claim 74.7%: from the card's own numbers (470.0 → 119.0) the arithmetic gives 74.68% — but that mixes units (470 is a decimal-MB-scale figure, 119 is MiB). In consistent units: (470,637,416 − 124,837,728) / 470,637,416 = 73.47%. The headline overstates the reduction by ~1.2 points because of the unit mix.
- RAM reduction claim 42.7%: (899.4 − 515.8) / 899.4 = 42.65% — internal arithmetic consistent. The absolute RAM values are the author's i5/PyTorch environment; see §5 for ours.

## 4. Retrieval probe (probe053.py; llama-server b12934, --embedding --pooling mean, c512, t4, this VM)
Own corpus (probe-corpus.json, written for this audit): 12 Indonesian passages (incl. hard-negative pairs: PDP reporting vs PDP sanctions; PPN vs PPh 21) and 8 queries (Indonesian direct ×4 incl. 2 hard-negative, paraphrase ×2, English→Indonesian cross-lingual ×2). This is NOT the card's benchmark (40 passages / 30 queries, unpublished — see §6); it is a small directional probe with pre-registered gold labels.
- Akal-Embed-Indo Q4_K_M: Recall@1 8/8 = 100%, MRR@10 1.0, mean hard-negative margin +0.3014 (per-query margins in probe-indo-q4.json).
- Akal-Embed-Indo Q8_0: Recall@1 100%, MRR@10 1.0, mean margin +0.2992.
- Akal-Embed-E5 Q4_K_M: Recall@1 100%, MRR@10 1.0, mean margin +0.0641.
- Margin ratio indo/e5 on this corpus: 0.3014 / 0.0641 = 4.70× — the card's headline "4.6× wider margin" REPRODUCES in direction and magnitude on an independent corpus; absolute margins are also close to the card's own table (indo +0.2676, e5 +0.0573).
- Embedding dimension from the live server: 384 for every text; returned vectors are unit-norm (norm 1.0).

## 5. Fidelity proxy, latency, memory (probe-*.json, vectors-*.json)
- Q4-vs-Q8 cosine over the same 40 texts (20 fidelity texts + 12 passages + 8 queries): mean 0.993525, min 0.990647. The card reports Q4 fidelity vs FP32 as 0.993366 (min 0.990741) and Q8 vs FP32 as 0.999495; if Q8 ≈ FP32, Q4-vs-Q8 should approximate Q4-vs-FP32 — and it matches to ~0.001 (mean) / ~0.0001 (min). This is a PROXY check (we did not run the FP32 model), labelled as such.
- indo-Q4 vs e5-Q4 cosine on the same texts: mean 0.387 — the two variants produce genuinely different vector spaces (consistent with §2's all-tensors-differ result).
- Latency on this throttled shared-vCPU VM (~1.5 CPU quota): median per-request 74.9 ms (Q4), 79.6 ms (Q8), 75.6 ms (e5); per-query values ranged 9.7–178.2 ms with a visible throttling pattern. The card's 12.74 ms (Q8) / 14.60 ms (Q4) on a dedicated i5-8250U were NOT reproduced as medians here; the fastest single queries (9.7–12.2 ms) show the model's own cost can be in that range, but this environment cannot confirm the card's figures. NOT a refutation — environment differs.
- Peak RSS (llama-server VmHWM after loading + 40 embedding requests, c512): Q4 280,888 KiB = 274.3 MiB; Q8 279.3 MiB; e5 274.1 MiB. All well under the card's "<520 MB" boundary and under its table values (515.8/519.0 MB, author's environment, method unstated). Our figure is a different runtime configuration (server, c512, CPU-only), so the card's exact 515.8 MB is UNVERIFIED, while the "<520 MB" claim is consistent with our measurement.
- Server cold start to /health OK: 3.0–3.6 s in this VM (not a card claim; recorded for the application chapter).

## 6. Card/preprint internal arithmetic (card-README.md, preprint.txt)
- Headline attribution slip: the card's lead paragraph attributes margin +0.0573 to "standard multilingual-e5-small", but in the card's own table +0.0573 is the Akal-Embed-E5 Q4_K_M row; the multilingual-e5-small FP32 row is +0.0582. The preprint's narrative uses +0.0582 correctly. Ratios: 0.2676/0.0582 = 4.598 ≈ 4.6× (preprint's basis); 0.2676/0.0573 = 4.670.
- RAM arithmetic 42.7% ✓ (see §3). Disk arithmetic 74.7% is unit-mixed (see §3).
- Table row "all-indo-e5-small-v4 (Q5_K_M)": disk 126.3 MB — identical to the Q8_0 row's figure, and no Q5_K_M file exists in this repository. UNVERIFIABLE from the repo; the identical size for two different precisions is implausible on its face (noted, not proven false — the Q5 file may exist elsewhere).
- The benchmark corpus (40 passages / 30 queries) is described in the card and preprint but is NOT published in the repo (repo files: 3 GGUF, imatrix, PDF, README). Recall@1/MRR/margin/fidelity values for that corpus are therefore UNVERIFIABLE directly; §4–§5 are independent small-scale reproductions of the same quantities.
- Preprint end-to-end table pairs the retriever with "Akal-1B Q4_K_M (768 MB)" — paper 048 measured that generator's file at 806,058,752 B (768.72 MiB), i.e. the same MiB-labelled-as-MB pattern.

## 7. Prior-research check (web search, 2026-12-07)
Searches "Akal-Embed-GGUF independent benchmark verification embedding" and "\"Akal-Embed\" Recall@1 MRR review test" found NO independent measured verification of Akal-Embed. Results were the author's own family pages (Akal-1B card), an HF//RADAR auto-summary of Akal-1B (not of Akal-Embed, and explicitly not an independent evaluation), and unrelated retrieval-evaluation material. This audit is, to our knowledge, the first independent file-and-measurement check of this embedding model.
