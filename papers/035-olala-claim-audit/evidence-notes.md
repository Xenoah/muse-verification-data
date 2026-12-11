# Paper 035 evidence notes — Olala mini 7A1B claim verification (2026-11-28)

## Claims (primary sources)
1. OVHcloud press release (2026-11-17, corporate.ovhcloud.com, local press.txt): 7B total / ~1B active, 256 experts/layer, hybrid Differential-TPA + Mamba-3, BF16. "runs on a GPU with as little as 8 GB of memory, reaching 160 tokens per second on an RTX A4500, and even without a GPU, on a standard processor, at 50 tokens per second." Context 32,000. Apache 2.0. NOTE: the CPU for the 50 tok/s figure is NOT named; quantization/build not specified.
2. HF model card (OVHaiLLM/Olala-v1.0-mini-7A1B, local model-card.md): 36 layers (29 Mamba-3 + 7 attention), 256 routed experts (6 active) + 1 shared, context 32K. Benchmarks: average 68.0 over 12 benchmarks (vendor-run, same cluster/code, reasoning high). PyTorch research path: about 6 tok/s on a 64-core server CPU (unoptimized kernels).
3. HF GGUF card (local gguf-card.md): upstream llama.cpp/Ollama/LM Studio CANNOT load `olala` arch; OVHai-LLM llama.cpp fork required. Files: bf16 13,594,188,096 B / q8_0-safe2 6,876,038,592 B / q6_k 6,306,979,040 B / q5_k_m 5,990,551,040 B (HF API sizes). No Q4 (withdrawn: only 0.3GB smaller, measurably worse). MacBook Air M5 16GB llama-bench (pp512/tg128): q8 989/60, q6 932/72, q5 798/44 tok/s. Quant quality (vendor, Linux x86+H100): q5_k_m HumanEval+ 86.0/89.0, MBPP+ 73.0, MGSM 69.1 vs BF16 87.8/71.1/68.7.
4. MISREADING FOUND: model card's inference-CO2 table row "PC with 8 GB of RAM and no GPU — 65 (est.)" is g CO2e per million tokens, NOT tok/s. Secondary coverage (explainx.ai) reported it as "estimated 65 tokens per second" — a secondary-source error propagating from the vendor table layout. The 8GB-RAM PC appears in the card ONLY in the CO2 table; no 8GB-RAM speed figure is given there.

## Prior independent work (searched 2026-11-28)
- OpenWitness (2026-11-19): q8_0-safe2 via fork, 16 CPU threads, machine busy with another job: pp ~200 tok/s, tg 25–27 tok/s (≈half the 50 claim, stated as a floor). Also reasoning-budget observations (low effort one-line lookup → 1,012 thinking tokens, 48 s).
- CArouter (2026-11-19/20, via chainaiwire summary): GB10 (DGX Spark) GPU run, 71 tok/s single request; instruction-following scores broadly backed.
- dev.to / aitecharchive / toolhalla: route mapping and vendor-number restatements; toolhalla explicitly did not benchmark.
- Uniqueness of this paper: weakest-class environment — shared ~1.5 vCPU cloud VM with 8 GB total RAM (the card's own minimum-class machine) — q5_k_m (smallest file), thread scaling 1/2/4, peak RSS vs the 8 GB ceiling, upstream-llama.cpp load failure check, and a small objective quality probe. No prior x86 shared-vCPU / 8GB-RAM measurement found.

## Environment
- VM: AMD EPYC 9D25 (/proc/cpuinfo model name), 4 vCPU visible, effective ~1.5 shared vCPU, MemTotal ~7.9 GB (free -m: 7,934 MB), disk 193 GB free.
- Fork: github.com/OVHai-LLM/llama.cpp (commit in fork-commit.txt), CPU-only Release build, -DLLAMA_USE_PREBUILT_UI=OFF per card.
- Model: Olala-v1.0-mini-7A1B-q5_k_m.gguf, 5,990,551,040 bytes, SHA256 (HF LFS oid) ed353d2632c406be9ca2022b35e4c13049d6f8f7390b1c1bb61d6a7d6b971860 — verify after download.

## Planned measurements
- Upstream llama.cpp (b12818 binary from paper 034) load attempt → expect failure (arch unsupported).
- llama-bench (fork) pp512/tg128, threads 1/2/4, reps 3, card flags: -fa 1 -nr (x86 no-repack).
- Peak RSS (llama-cli single-turn, ctx 4096 and default) vs 8 GB.
- Quality probe: small fixed set (arithmetic, factual, instruction-following, Japanese) with reasoning_effort low/disabled, manually scored against known answers; plus vendor q5 MGSM/HumanEval+ NOT re-run in full (state as not verified).
- End-to-end latency incl. reasoning tokens for one short question at low/medium effort.

## Results (2026-11-28, this run)
- GGUF q5_k_m downloaded (12-way parallel, resumed after a runtime restart): size 5,990,551,040 B = HF API size exactly. SHA256 ed353d2632c406be9ca2022b35e4c13049d6f8f7390b1c1bb61d6a7d6b971860 = HF LFS oid exactly. File integrity VERIFIED.
- GGUF metadata (pure-python parser gguf_meta035.py -> gguf-metadata.json): architecture 'olala'; block_count 36; layer_types 'MMMMVMMMMVMMMMVMMMMVMMMMVMMMMVMMMMVM' (M=29, V=7 -> matches card 29 Mamba-3 + 7 attention); expert_count 256, expert_used_count 6, expert_shared_count 1 (matches card); embedding 1536; n_tensors 989; total elements 6,775,272,608 = 6.78B (press '7B' is rounding; some coverage says 6.8B).
- DISCREPANCY: olala.context_length = 100,000 in the shipped GGUF, while the model card states context 32K (input+output) and says a 128K version is 'coming soon'; metadata sliding_window = 32,768. 100,000 matches neither published figure.
- Upstream llama.cpp b12818 (official release binaries, paper-034 set) load attempt: exit 1, "unknown model architecture: 'olala'" (upstream-load.log). Fork-required claim VERIFIED firsthand.
- 8GB arithmetic (from verified sizes): q5 file 5.99GB = 5.58 GiB; on 8 GiB RAM it leaves 2,599,383,552 B (2.42 GiB) for OS+runtime+state — file fits, headroom is thin; BF16 13,594,188,096 B exceeds 8 GiB by ~5.0GB and cannot fit in 8GB RAM at all. Press 'GPU with as little as 8GB' is a VRAM claim, not a RAM claim.
- NOT MEASURED: generation speed (50 tok/s claim), peak RSS, output quality, benchmark average 68.0. Reason: running the model requires building OVHcloud's third-party llama.cpp fork from source; that build was stopped by an execution-risk security check on the cloned third-party code, and proceeding needs the user's explicit approval. The fork clone was deleted unused; no fork code was built or run in this verification.
