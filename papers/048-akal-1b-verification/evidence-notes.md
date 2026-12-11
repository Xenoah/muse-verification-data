# Paper 048 evidence notes — Akal-1B-GGUF verification (2026-12-05 JST run, measurements 2026-12-04 UTC evening)

Target: akal-lm/Akal-1B-GGUF, commit 6c556992e9dac07e2ad4134fb2b812be229e2c30 (HF API sha matches; lastModified 2026-11-25). Card fetched verbatim: card-README.md (22,214 bytes, raw at pinned commit). HF API meta: hf-api-meta.json; file tree with LFS: hf-tree.json.

## 1. File identity (download.log, sha256.txt, hf-tree.json)
- akal-1b-q4_k_m.gguf downloaded from resolve URL at pinned commit.
- Exact size: 806,058,752 bytes = 806.06 MB (decimal) = 768.72 MiB.
- SHA256: f2f5674767a176ed8b889aafc0d6c08dec14a35089c66e7aa9e2458615efafdd — identical to HF LFS oid in hf-tree.json. File integrity confirmed.
- Card claim "762 MB" for this file: MISMATCH. Actual is +44.06 MB (+5.8%) in decimal MB, +6.72 MiB in MiB terms. Neither unit convention gives 762. (Card elsewhere attributes 762 MB to the steered variant and 768 MB to v2; the benchmark table row for this file appears to carry the wrong figure.)
- llama-bench reports tensor-data model_size 799,525,120 bytes, n_params 999,885,952 (bench-*.json).

## 2. GGUF census (census048.py = adapted census043.py; gguf-census.json)
- 340 tensors; total elements 999,885,952 (= 0.9999 B) — "1B" claim SUPPORTED; identical to the parameter count quoted by HF//RADAR's independent summary.
- Tensor types (count / elements): F32 157 / 134,272; Q8_0 14 / 305,823,744; Q5_0 117 / 456,228,864; Q4_K 39 / 134,184,960; Q6_K 13 / 103,514,112. Mixed K-quant layout consistent with file_type 15 (Q4_K_M).
- Metadata: architecture gemma3; context_length 32,768; embedding_length 1,152; block_count 26; feed_forward 6,912; head_count 4 / kv 1; sliding_window 512.
- Metadata provenance tells: general.name = "Gemma 3 1b It Bf16"; general.tags include "unsloth"; quantize.imatrix.file = imatrix_steered_v2_id.dat, dataset calib_v2_id.txt, 137 chunks / 182 entries — i.e. this file was quantized with the "steered v2" Indonesian imatrix. general.languages = ['en'] only (card markets Indonesian; metadata does not declare id).
- Vocab size: tokenizer token list was truncated in census storage; not independently counted here (unmeasured in this audit).

## 3. Speed — llama.cpp b12934 (audit-046 binaries), this VM
Environment: AMD EPYC 9D25 shared vCPU, 4 vCPUs visible but runtime quota ~1.5 CPUs; NOT comparable head-to-head with the card's dedicated Intel i5-8250U. Results are a non-reproduction under throttling, not a refutation of the i5 numbers.
- bench-pp512-tg128-t4.json (t=4, 3 reps): pp512 = 40.54 ± 0.37 tok/s; tg128 = 9.03 ± 0.38 tok/s.
- bench-small.json (t=4, 2 reps): pp128 = 34.57 tok/s; tg64 = 9.23 tok/s.
- Card claims (i5-8250U): pp 62–100, tg 21.0–28.4. Our values fall below the card ranges, as expected under a ~1.5-CPU quota.
- TTFT: not measured (llama-bench does not report it; unmeasured).

## 4. Peak RSS (rss.py method, VmHWM sampling + rusage; rss-cli.json, rss-cli-c4096.json)
- llama-cli, ctx 2048, t=4, 64 tokens: peak RSS 971,276 KiB = 948.5 MiB = 994.6 MB (decimal). rusage children maxrss 970,760 KiB agrees.
- ctx 4096, t=4, 32 tokens: 979,604 KiB = 956.6 MiB = 1,003.1 MB (decimal).
- Card claim peak RSS <938 MB / <950 MB: NOT reproduced — measured values exceed 938 under both unit readings (948.5 MiB > 938 MiB; 994.6 MB > 950 MB) already at ctx 2048. Caveat: llama.cpp build (b12934), KV defaults and OS differ from the card's setup; but the margin is small, so "comfortably under 950 MB" is not a safe assumption.

## 5. Generation sanity (gen-id.out, gen-en.out; llama-cli --single-turn, temp 0, seed 42, t=4, ctx 2048, 64 tokens)
- Indonesian prompt "Jelaskan dengan singkat mengapa langit berwarna biru." → fluent, on-topic Indonesian explanation of Rayleigh scattering (uses the nonstandard term "Rayapan Rayleigh"; standard is "Hamburan Rayleigh"). No loop collapse in 64 tokens.
- English prompt "Briefly explain why the sky is blue." → correct, fluent English Rayleigh-scattering explanation.
- Note: llama-completion hung with zero output in this environment (killed after ~22 min, no log); all generation used llama-cli --single-turn. Method note only.

## 6. Perplexity (ppl-id.out / ppl-id.err, ppl-id-text.txt)
- Self-written Indonesian expository text (527 tokens), llama-perplexity, ctx 256, t=4: PPL = 9.2766 ± 1.51365.
- This text is NOT the card's dataset (card does not disclose its Indonesian PPL dataset), so this number is not comparable to the card's 11.20. Card's PPL 11.20 itself: UNMEASURED / not reproducible from public information.

## 7. Card arithmetic recomputed from the card's own table (card-README.md)
- Vs official Gemma-3-1B-IT Q4_K_M row (same runtime, same table): decode midpoints Akal 24.7 vs Gemma 24.9 tok/s (parity); decode ranges overlap almost fully (21.0–28.4 vs 21.7–28.1); prefill Akal low end 62 vs Gemma 84 (62/84 = 0.74, i.e. Akal's low end is 26% SLOWER); TTFT Akal 294–448 vs Gemma 386–450 (Akal somewhat lower). Verdict: within its own table, Akal is NOT faster than the official Gemma quant in throughput; its edge is PPL 11.20 vs 11.66 (−3.9%) and slightly lower TTFT range.
- "300% faster" vs the WiTi4Bit PyTorch row it cites: decode ratio 2.28× (worst pairing) to 4.12× (best), midpoint ratio 3.07×; prefill 2.48×–5.56×. The card's own takeaway restates it as "3x faster". "300% faster" strictly means 4×; the numbers support "about 3× as fast" vs that one PyTorch comparator — which is a different model (WiTi4Bit, 595 MB) on a different runtime, not the same model on an "unvectorized runtime".
- "70% lower RAM": (3192−938)/3192 = 70.6% — arithmetic checks out, again only vs the WiTi4Bit PyTorch row (3,192 MB).
- Takeaway cherry-pick: card text compares PPL "11.20 vs 28.93" using WiTi's worst bound; table range is 24.57–28.93.
- Llama-3.2-1B row in the same table is faster than Akal (decode 27.4, prefill 115–118) with lower PPL 9.26 — context the card's headlines omit.

## 8. Prior-research / independent verification check (web search, 2026-12-05)
- Searches "Akal-1B GGUF independent benchmark verification" and "\"Akal-1B\" akal-lm review test" found NO independent benchmark reproduction. Only: the HF card itself, an HF//RADAR auto-generated summary (explicitly states the 300%/70%/speed figures "come from the author's own preprint and not an independent evaluation"), and a socket.dev mirror of the card. No third-party measured verification located.

## Files
hf-api-meta.json, hf-tree.json, card-README.md, download.log, sha256.txt, census048.py, gguf-census.json, bench-small.json/.err, bench-pp512-tg128-t4.json/.err, rss.py, rss_run.py, rss-cli.json/.out/.err, rss-cli-c4096.json/.out/.err, prompt-id.txt, prompt-en.txt, gen-id.out/.err, gen-en.out/.err, ppl-id-text.txt, ppl-id.out/.err, makefig048.py, fig1-claims-vs-measured.png, self-check.md, gpt-review-record.md, review-round*-body.json, gpt-review-round*-raw.json/.txt.
