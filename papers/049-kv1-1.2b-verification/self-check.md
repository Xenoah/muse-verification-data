# Paper 049 self-check (separate pass, 2026-12-05)

Re-collated every number in paper-049-kv1-verification.md against raw evidence:

- File sizes (9): BENCHMARKS.md vs hf-tree.json LFS sizes — script-verified 9/9 byte-exact. PASS
- SHA256 of 3 downloaded files vs SHA256SUMS and LFS oids: Q4_K_M 0c034631..., Q8_0 e7140909..., BF16 ca79b686... all match. PASS (first BF16 download truncation of 5,309,438 bytes detected by this check and re-fetched by range-resume; recomputed shortfall 2,343,329,824-2,338,020,386 = 5,309,438 matches paper.)
- Census: 148 tensors / 1,170,340,608 elements for both Q4_K_M and Q8_0 (gguf-census-*.json); HF gguf.total and llama-bench model_n_params agree. PASS
- KV arithmetic recomputed: 6 layers x 8 heads x 64 dim x 2 x 2B = 12,288 B/token; x32,768 = 384.0 MiB; BQ2_0 1,920 B/token; x32,768 = 60.0 MiB; ratio 6.4. All match paper. PASS
- Attention layer indices from head_count_kv array [0,0,8,0,0,8,0,0,8,0,8,0,8,0,8,0] = layers 2,5,8,10,12,14. PASS
- Bench values transcribed from bench-q4km-t4/t2.json, bench-q8-t4.json. PASS
- RSS values from rss-c2048.err / rss-c32768.err JSON blocks (1,244.0 / 1,357.0 MiB); diff 113.0; theoretical 30,720-token fp16 KV = 360.0 MiB recomputed. PASS
- KL statistics transcribed from kl-BF16.out / kl-Q4_K_M.out / kl-Q8_0.out final statistics blocks: BF16 KLD 0.000000, top-1 100.000%; Q4_K_M KLD 0.034689+-0.000577, top-1 89.652+-0.343%; Q8_0 KLD 0.000841+-0.000013, top-1 98.242+-0.148%. Derived comparisons recomputed: Q4 KL +7.72% rel, top-1 -0.495pt; Q8 KL -0.36% rel, top-1 -0.160pt; floor ratio 0.000844/0.000045 = 18.8 (~19x as written). PASS
- BF16 subset PPL 16.9883+-0.57294 from kl-base.err final estimate. PASS
- License: LICENSE line 33 Threshold = $10,000,000. PASS
- bq2_0 error: ct-bq2.err "Unsupported cache type: bq2_0", exit 1; allowed types from cachetype-help.txt. PASS
- Params label: 1,170,340,608 / 1.2e9 = 97.53%; paper says label is ~2.5% larger than actual. PASS
- Personal email pattern in paper: 0 matches. Disclaimer block present; chapter headings use 第X章 form; 活用方法 chapter grounded only in this paper's measurements. PASS
- Character count: 7,115 chars (python len), in line with recent installments.

Result: PASS. No corrections needed.
