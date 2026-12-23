---
license: mit
language:
  - ja
  - en
tags:
  - qwen3
  - slm
  - from-scratch
  - router
  - intent-classification
  - gguf
  - llama-cpp
  - noahs-ark
---

# Noah's Ark Router 126M (GGUF)

> **Apps & Main Model**: Built as **Tier 2** of the 3-Tier local LLM architecture in **[Noah's Ark Desktop (GitHub)](https://github.com/YUMEMl/Noahs-Ark)** alongside **[Noah's Ark 9B v4 (GGUF)](https://huggingface.co/y0mes/Noahs-Ark-9B-GGUF)**, and compatible with standalone **`llama.cpp`**.

**Noah's Ark Router 126M** is a **125.86M-parameter Qwen3-architecture small language model (SLM)** trained completely from scratch on a 177.5M-token curated Japanese/English/Code corpus with a custom 32k BPE tokenizer and 2,048-token context window, then instruction-tuned for **4-class JSON intent routing** (`chat` / `code` / `rag` / `agent`) and lightweight Japanese/English/Code assistance.

It runs effortlessly alongside a 9B main model on **8–12 GB GPUs** (`~20 ms` median latency) or **100% on CPU (`0 MiB` VRAM, `~73.5 ms` median latency)**.

---

## Available Files & Benchmarks

| File | Quantization | Size | Router Val (`n=60`) | Valid JSON | Median Latency (GPU) | Speed |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `Noahs-Ark-Router-126M-F16.gguf` | `F16` (Recommended) | 253.1 MB / 241.4 MiB | **96.7%** (58/60, 95% CI `[88.6%, 99.1%]`) | 100.0% | **20.7 ms** (TTFT 24.8 ms) | 437.5 tok/s |
| `Noahs-Ark-Router-126M-Q8_0.gguf` | `Q8_0` (Compact) | 135.2 MB / 128.9 MiB | **95.0%** (57/60, 95% CI `[86.3%, 98.3%]`) | 100.0% | **21.8 ms** (TTFT 21.2 ms) | 515.2 tok/s |

> Verify file integrity anytime against [`SHA256SUMS.txt`](SHA256SUMS.txt).

---

## Architecture & Pretraining

- **Architecture**: Qwen3-compatible (`qwen3`, GQA + QK-Norm + SwiGLU + RoPE, `n_embd=768`, `n_ctx=2048`, `125,856,512` params)
- **Tokenizer**: Custom 32,768-vocab BPE (HF ↔ GGUF 100% exact token-ID & detokenize equivalence verified; max diff `5.25×10⁻⁶`)
- **Open Pretraining Corpus** (~709 MiB / 177.5M tokens):
  - Japanese: `wikimedia/wikipedia` (`20231101.ja`)
  - Code (Rust / Python / TypeScript / C++): `bigcode/the-stack-smol-xl`
  - English Educational: `HuggingFaceTB/cosmopedia-100k`, `roneneldan/TinyStories`
- **Multi-turn & Contrastive SFT**: Multi-turn dialogues, short `<local_document>` RAG, contrastive Rust/Python/TS/C++ code pairs, and 4-class intent routing (zero leakage against the 60-question held-out evaluation set).

---

## 4-Class Router Prompt Specification

System prompt (must match exactly for peak 96.7% accuracy):

```text
あなたはローカルLLMアプリの意図分類ルーターです。ユーザーの入力を chat / code / rag / agent の4クラスのいずれかに分類し、必ず {"route":"<class>"} の1行JSONのみを出力してください。
```

Output format:

```json
{"route":"code"}
```

---

## Quick Start (`llama-server`)

### GPU Mode (~20 ms latency)

```powershell
llama-server.exe -m Noahs-Ark-Router-126M-F16.gguf -ngl 99 -c 2048 -np 1 --jinja --host 127.0.0.1 --port 1236 --alias noahs-ark-router-126m
```

### CPU-Only Mode (`0 MiB` GPU VRAM, ~73.5 ms median)

```powershell
llama-server.exe -m Noahs-Ark-Router-126M-F16.gguf -ngl 0 --device none -c 2048 -np 1 --jinja --host 127.0.0.1 --port 1236 --alias noahs-ark-router-126m
```

---

## 日本語概要（Japanese Summary）

- **Noah's Ark Router 126M** は、177.5M トークンの公開日英・コードコーパスと独自 32k BPE トークナイザからフルスクラッチ事前学習した **125.86M パラメータの超軽量 Qwen3 互換ルーター SLM** です。
- **[Noah's Ark Desktop](https://github.com/YUMEMl/Noahs-Ark)** の Auto-Router（Tier 2）として動作し、ユーザー入力を `chat` / `code` / `rag` / `agent` の 4 クラスへ **96.7%（F16）・JSON 出力 100%・約 20 ms（GPU）／約 73.5 ms（CPU のみ・VRAM 0 MiB）** で自動振り分けします。
- メインモデルには **[Noah's Ark 9B v4 (GGUF)](https://huggingface.co/y0mes/Noahs-Ark-9B-GGUF)** との組み合わせを推奨しています。

---

## Limitations & License

- **Limitations**: At 126M parameters and 177.5M pretraining tokens, general world knowledge is intentionally minimal. Use it as a fast intent router / lightweight helper paired with a larger main model (such as **[Noah's Ark 9B v4](https://huggingface.co/y0mes/Noahs-Ark-9B-GGUF)**).
- **License**: Released under the [MIT License](LICENSE).
