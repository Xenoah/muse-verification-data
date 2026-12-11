# Self-check — paper 045 (separate pass, 2026-12-04)
All derived values recomputed from raw evidence:
- Non-embedding: 2,516,756,480 - 267,386,880*2 = 1,981,982,720 == upstream figure OK
- Embedding share: 534,773,760 / 2,516,756,480 = 21.25% -> paper 21.2% OK
- Q4_K_M / Q8_0 size: 1,561,320,672 / 2,679,712,704 = 58.26% -> 58.3% OK
- CPU tg ratio: 11.23 / 102.6 = 10.95% -> paper 10.9% OK
- RSS diff: (2,370.9-1,861)/1,861 = 27.40% OK
- KV/token: 42*2*128*2*2 = 43,008 B; ctx8192 = 336.0 MiB; ctx131072 = 5.25 GiB OK
- File size in MiB: 1,488.99 -> paper corrected to 1,489.0 MiB OK
- q8-KV RSS: 5,003,232 KB = 4.77 GiB OK
- PPL: 15.6429 vs card 15.65 -> diff -0.0071 (-0.045%) OK; chunks 89*512 = 45,568 tokens OK; cumulative range in log 13.8024..17.5291 -> paper 13.80-17.53 OK (chunk indices corrected to 13/33)
- 237*419 = 99,303 OK; Chinese probe sentence count = 3 (three 。) OK
- "[Start thinking]" occurrences in probes.json and server.log: 0 OK
- Email-pattern scan of draft: 0 matches OK
- Disclaimer block present; chapters use 第X章 form; 活用方法 chapter grounded in this paper's measurements only OK
Result: PASS (after the 1,489.2->1,489.0 MiB and 約1.5倍->約1.6倍 corrections, both applied before the ChatGPT gate)
