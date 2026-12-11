---
language:
- id
- en
license: gemma
tags:
- gemma
- gemma3
- gguf
- speculative-decoding
- micro-lm
- edge-ai
- cpu-inference
- llama-cpp
- indonesian-nlp
- importance-matrix
base_model: google/gemma-3-270m-it
library_name: gguf
pipeline_tag: text-generation
---

# ⚡ Akal-Nano-270M: Sub-350MB Edge Micro-LM & Speculative Decoding Draft Engine (GGUF Edition)

<p align="center">
  <img src="https://raw.githubusercontent.com/ggml-org/llama-brand/master/logo/png/lockup/llama-cpp/logo-llama-cpp-light.png" width="240" alt="llama.cpp logo"/>
  <br/>
  <a href="https://huggingface.co/google/gemma-3-270m-it"><img src="https://img.shields.io/badge/Base_Model-Gemma--3--270M--IT-4285F4?style=flat-square&logo=google" alt="Base Model"/></a>
  <a href="https://huggingface.co/akal-lm/Akal-Nano-270M-GGUF"><img src="https://img.shields.io/badge/Footprint-230--278_MB_GGUF-blue?style=flat-square" alt="Footprint"/></a>
  <a href="https://huggingface.co/akal-lm/Akal-1B-GGUF"><img src="https://img.shields.io/badge/Target_Duet-Akal--1B--Steered-purple?style=flat-square" alt="Target Duet"/></a>
  <a href="https://github.com/ggml-org/llama.cpp"><img src="https://img.shields.io/badge/Speculative_Speedup-+38.9%25_on_RAG-brightgreen?style=flat-square" alt="Speculative Speedup"/></a>
</p>

**Akal-Nano-270M** is an ultra-lightweight **270-Million Parameter Micro-LM (230–278 MB)** calibrated with an **Indonesian Importance Matrix (`imatrix_270m_id.dat`)** on top of Google DeepMind's `google/gemma-3-270m-it`.

It is engineered for two specialized roles on GPU-less edge CPUs:
1. **SIMD-Aligned Speculative Decoding Draft Engine (`akal-nano-270m-q4_0.gguf`, 230 MB):** Sharing the exact 256,000-token vocabulary of [`Akal-1B`](https://huggingface.co/akal-lm/Akal-1B-GGUF), it generates draft tokens at **95.3–96.7 tokens/sec** on a 4-core Intel Core i5-8250U CPU. When paired with `Akal-1B-Steered Q4_K_M` via `llama-speculative`, it achieves an **87.69% average draft acceptance rate (91.57% on Grounded RAG, 94.59% on JSON extraction)** and boosts end-to-end CPU decoding speed by **+22.4% overall (+38.9% on RAG SOP extraction, reaching 30.67–32.06 tok/s)** with zero mathematical alteration to the target model's output distribution.
2. **Ultra-Fast Standalone Micro-Classifier & Intent Router (`akal-nano-270m-q4_k_m.gguf`, 241 MB):** Operates within **328.6 MB Peak RAM**, delivering **68–91 ms Time-To-First-Token (TTFT)** and **89.8 tokens/sec** interactive decoding for ultra-constrained IoT gateways and sub-512MB containers.

* **Developer / Researcher:** Muhammad Luqni Baehaqi ([@luqni](https://huggingface.co/luqni) &bull; [[email redacted]](mailto:[email redacted]))
* **Organization:** [Akal LM Initiative (`akal-lm`)](https://huggingface.co/akal-lm)
* **Companion Target Model:** [`akal-lm/Akal-1B-GGUF`](https://huggingface.co/akal-lm/Akal-1B-GGUF)
* **Research Preprint (Vol. 3):** [📄 Download Akal_Vol3_Architecture_Research_Paper.pdf](https://huggingface.co/akal-lm/Akal-Nano-270M-GGUF/resolve/main/Akal_Vol3_Architecture_Research_Paper.pdf) (CC-BY 4.0)

---

## 🎯 Intended Use & Capability Boundaries (Managing Expectations)

As a **270M-parameter micro-model (~230–241 MB)**, `Akal-Nano-270M` has roughly 1/4th the capacity of `Akal-1B`. Understanding its realistic boundaries is critical for production engineering:

### ✅ Recommended Sweet Spots
1. **Speculative Decoding Draft Companion for `Akal-1B` (`Q4_0` Edition):**
   - Accelerating structured RAG extraction, JSON formatting, and deterministic Q&A on `Akal-1B` or `Akal-1B-Steered` by **+20.8% to +38.9%** on CPUs with $\ge 1.4$ GB free RAM.
2. **Sub-100ms Intent Classification & Routing (`Q4_K_M` / `Q8_0` Editions):**
   - Ultra-fast classification of user commands (e.g., routing a query to local RAG vs web search vs calculator) with **68–91 ms TTFT**.
3. **Simple Keyword/Entity Extraction & Format Normalization:**
   - Extracting basic fields (dates, quantities, item names) from short text snippets where a 330 MB RAM ceiling is strictly enforced.

### ❌ Non-Goals & Limitations
1. **Not a Standalone Conversational Knowledge Engine:**
   - A 270M model cannot reliably hold deep multi-turn conversations or recall open-ended world facts without hallucinating. Use [`Akal-1B-Steered`](https://huggingface.co/akal-lm/Akal-1B-GGUF) paired with [`Akal-Embed`](https://huggingface.co/akal-lm/Akal-Embed-GGUF) and [`Akal-Rerank`](https://huggingface.co/akal-lm/Akal-Rerank-GGUF) for RAG Q&A.
2. **Why Two 4-Bit Variants (`Q4_0` vs `Q4_K_M`)?**
   - **Use `Q4_0` for Speculative Decoding:** `Q4_0` uses uniform 32-weight blocks without super-block bit-unpacking overhead, making its raw AVX2 draft speed **69.5% faster** (`96.65 tok/s` vs `57.01 tok/s` on `tg128`), which is essential to beat the speculative verification overhead on CPU.
   - **Use `Q4_K_M` or `Q8_0` for Standalone Micro-Tasks:** `Q4_K_M + imatrix` preserves much better standalone perplexity (`28.47` vs `36.78` on `Q4_0`) and edge task accuracy (`66.67%` vs `33.33%`).

---

## 📊 Empirical Benchmarks (Intel Core i5-8250U, 4 Threads, Pure CPU)

### 1. Speculative Decoding Duet with `Akal-1B-Steered Q4_K_M`
Evaluated via `llama-speculative` across 3 Indonesian industrial workloads (Grounded RAG SOP Extraction, Structured JSON Normalization, Technical QA):

| Decoding Mode | Draft Engine | Mean Decode Speed | RAG SOP Decode | JSON Decode | Draft Acceptance Rate | Peak RAM (RSS) | Speedup vs Baseline |
|---|---|---|---|---|---|---|---|
| **Mode 6: SIMD Neural Duet (Best)** | **`Akal-Nano-270M Q4_0 (+imatrix)`** | **29.23 tok/s** | **30.67 tok/s (+38.9%)** | **32.06 tok/s (+20.8%)** | **87.69% (RAG: 91.57%)** | **1,308.4 MB** | **1.224× (+22.4%)** |
| Mode 3: Zero-RAM N-Gram Hash | `ngram-mod (N=3, M=2..4)` (0 MB) | 23.21 tok/s | 25.67 tok/s (+16.3%) | 15.84 tok/s | 52.92% (RAG: 64.29%) | **970.7 MB** | 0.972× (RAG: **1.163×**) |
| Mode 1: Autoregressive Baseline | None (`Akal-1B-Steered` alone) | 23.88 tok/s | 22.08 tok/s | 26.53 tok/s | — | **951.5 MB** | 1.000× |
| Mode 5: K-Quant Neural Duet | `Akal-Nano-270M Q4_K_M (+imatrix)` | 18.96 tok/s | 19.37 tok/s | 20.13 tok/s | 85.70% (RAG: **96.43%**) | 1,278.7 MB | 0.794× *(Unpack overhead)* |

### 2. Standalone Micro-LM Performance

| Model Variant | Disk Size | Peak RAM (RSS) | Prefill (`pp512`) | Decode (`tg128` / Interactive) | Median TTFT | PPL Indonesian (↓) | Edge Task Acc |
|---|---|---|---|---|---|---|---|
| **Akal-Nano-270M Q8_0 (Ours)** | **278.0 MB** | **350.6 MB** | **692.9 tok/s** | **71.4 / 81.5 tok/s** | **79.5 ms** | **27.85** | **66.67%** |
| **Akal-Nano-270M Q4_K_M (+imatrix)** | **241.4 MB** | **328.6 MB** | **626.0 tok/s** | **57.0 / 89.8 tok/s** | **91.2 ms** | **28.47** | **66.67%** |
| **Akal-Nano-270M Q4_0 (+imatrix)** | **230.4 MB** | **355.3 MB** | **679.2 tok/s** | **96.7 / 95.3 tok/s** | **69.0 ms** | 36.78 | 33.33% |
| `Gemma-3-270M-IT Q4_K_M` (No imatrix) | 241.4 MB | 328.6 MB | 625.4 tok/s | 62.5 / 89.6 tok/s | 91.1 ms | 29.04 | 50.00% |
| `Gemma-3-270M-IT BF16` (Reference) | 517.7 MB | 590.5 MB | 777.0 tok/s | 45.7 / 45.3 tok/s | 80.8 ms | 27.49 | 50.00% |

---

## 🚀 Try It Yourself (`llama.cpp`)

### 1. Run Speculative Decoding Duet with `Akal-1B-Steered` (+38.9% RAG Speedup)
```bash
./llama-speculative \
  -m akal-1b-steered-q4_k_m.gguf \
  -md akal-nano-270m-q4_0.gguf \
  --spec-type draft-simple \
  --spec-draft-n-max 3 --spec-draft-n-min 1 --spec-draft-p-min 0.75 \
  -p "<start_of_turn>user\nBerdasarkan SOP Sanitasi: Matras King wajib divakum dengan kecepatan 22.000 RPM selama 45 menit dan disinari UV-C 15 menit. Ekstrak parameter SOP ke dalam format JSON ringkas!<end_of_turn>\n<start_of_turn>model\n" \
  -t 4 -c 2048 --temp 0.0
```

### 2. Run Zero-RAM N-Gram Speculative Decoding (When Free RAM < 1 GB)
```bash
./llama-speculative \
  -m akal-1b-steered-q4_k_m.gguf \
  --spec-type ngram-mod \
  --spec-ngram-mod-n-match 3 --spec-ngram-mod-n-min 2 --spec-ngram-mod-n-max 4 \
  -p "<start_of_turn>user\nRingkas dokumen SOP di atas dalam 3 poin utama.<end_of_turn>\n<start_of_turn>model\n" \
  -t 4 -c 2048 --temp 0.0
```

---

## 📦 Files in this Repository

* **`akal-nano-270m-q4_0.gguf`** (230 MB): Primary SIMD-aligned speculative draft model calibrated with `imatrix_270m_id.dat` (96.7 tok/s draft velocity).
* **`akal-nano-270m-q4_k_m.gguf`** (241 MB): Balanced standalone 4-bit micro-LM calibrated with `imatrix_270m_id.dat` (328 MB RAM, 28.47 Indonesian PPL).
* **`akal-nano-270m-q8_0.gguf`** (278 MB): High-precision 8-bit micro-LM edition (27.85 Indonesian PPL).
* **`imatrix_270m_id.dat`** (175 KB): Indonesian multi-domain activation importance matrix for Gemma-3-270M.
* **`Akal_Vol3_Architecture_Research_Paper.pdf`**: Full bilingual research preprint (Vol. 3).

---

## 📜 Citation

```bibtex
@article{baehaqi2026akalvol3,
  title={Pre-Quantization Weight-Space Surgery, Hybrid Speculative Decoding, and Cross-Encoder Reranking for Sovereign Edge RAG Systems on GPU-less CPUs},
  author={Baehaqi, Muhammad Luqni},
  journal={Akal LM Research Preprint Series},
  volume={3},
  year={2026},
  publisher={Akal LM Initiative (akal-lm)}
}
```
