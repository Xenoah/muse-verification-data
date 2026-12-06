---
license: apache-2.0
base_model: Kenvenx/Arabian-Agent-Qwen3-0.6B
base_model_relation: quantized
pipeline_tag: text-generation
library_name: gguf
language:
  - ar
  - en
tags:
  - gguf
  - llama.cpp
  - qwen3
  - arabic
  - tool-use
  - agent
  - openclaw
---

<div align="center">

# ⚡ Arabian-Agent GGUF
### Arabic-first tool calling, ready for local inference

Quantized builds of [Arabian-Agent-Qwen3-0.6B](https://huggingface.co/Kenvenx/Arabian-Agent-Qwen3-0.6B) for llama.cpp-compatible runtimes.

[🧠 Original Transformers model](https://huggingface.co/Kenvenx/Arabian-Agent-Qwen3-0.6B) · [📦 GGUF files](https://huggingface.co/Kenvenx/Arabian-Agent-Qwen3-0.6B-GGUF)

![License](https://img.shields.io/badge/license-Apache--2.0-blue)
![Format](https://img.shields.io/badge/format-GGUF-7c3aed)
![Parameters](https://img.shields.io/badge/parameters-0.6B-059669)
![Languages](https://img.shields.io/badge/Arabic-English-f59e0b)

</div>

---

## 🎯 Choose your quantization

**Not sure? Start with Q4_K_M.** It is the default balance for this model. If you have more memory and prioritize fidelity, try Q6_K or Q8_0. For very limited memory, Q3_K_M is the smallest option here—verify its outputs carefully.

| Quantization file | Approx. size | Approx. memory to load | Best starting point |
|---|---:|---:|---|
| `Qwen3-0.6B-v4-Q3_K_M.gguf` | 325 MiB | ~0.6 GB | Tight memory budgets |
| `Qwen3-0.6B-v4-Q4_K_M.gguf` | 373 MiB | ~0.7 GB | **Recommended default** |
| `Qwen3-0.6B-v4-Q5_K_M.gguf` | 418 MiB | ~0.8 GB | Extra quality headroom |
| `Qwen3-0.6B-v4-Q6_K.gguf` | 467 MiB | ~0.9 GB | High fidelity |
| `Qwen3-0.6B-v4-Q8_0.gguf` | 604 MiB | ~1.0 GB | Largest / near-lossless quant |

Memory estimates are approximate and exclude context/KV cache, runtime overhead, and other applications. Quantization can change outputs; test on your own prompts.

## 📈 CPU benchmark

Reported with llama.cpp b11888 on the project's 4-thread CPU laptop. `pp512` = prompt processing; `tg128` = token generation.

| Quant | Prompt processing | Token generation |
|---|---:|---:|
| Q3_K_M | 108.5 ± 2.2 tok/s | 31.2 ± 0.1 tok/s |
| **Q4_K_M** | **99.4 ± 11.2 tok/s** | **29.4 ± 1.5 tok/s** |
| Q5_K_M | 95.1 ± 1.4 tok/s | 25.6 ± 2.8 tok/s |
| Q6_K | 88.6 ± 14.0 tok/s | 21.3 ± 2.2 tok/s |
| Q8_0 | 58.9 ± 10.8 tok/s | 18.9 ± 1.8 tok/s |

These are measurements from one machine/build, not universal speed guarantees.

## 🚀 Run it locally

### llama.cpp — chat

```bash
llama-cli -hf Kenvenx/Arabian-Agent-Qwen3-0.6B-GGUF:Q4_K_M
```

### llama.cpp — local API server

```bash
llama-server -hf Kenvenx/Arabian-Agent-Qwen3-0.6B-GGUF:Q4_K_M --ctx-size 8192
```

### Ollama

```bash
ollama run hf.co/Kenvenx/Arabian-Agent-Qwen3-0.6B-GGUF:Q4_K_M
```

### LM Studio

```bash
lms get https://huggingface.co/Kenvenx/Arabian-Agent-Qwen3-0.6B-GGUF@Q4_K_M
```

## 🧩 Prompting for tool calls

The model expects the available tools to be described in the system prompt. Minimal example:

```text
You are an AI agent. Use only tools listed below.
Available tools:
search(query: str) -> list — search the web.

When a tool is needed, output:
<tool>
{"name":"search","arguments":{"query":"..."}}
</tool>
Do not invent tool results. Answer in the user's language.
```

Example user request: `ابحث لي عن أخبار الذكاء الاصطناعي في السعودية`

Expected output shape:

```text
<tool>
{"name":"search","arguments":{"query":"أخبار الذكاء الاصطناعي في السعودية"}}
</tool>
```

**Recommended decoding:** greedy or temperature ≤ 0.2 for tool calls. If available, disable the Qwen3 thinking mode for direct tool output.

## 📊 What the original model achieved

On the project's frozen 354-example evaluation set:

| Metric | Result |
|---|---:|
| Tool selection accuracy | 98.16% |
| Exact argument match | 82.03% |
| Valid output rate | 99.72% |
| Arabic tool selection | 100.00% |
| Arabic exact argument match | 83.58% |
| False completions | 0 |

These are results for the original model evaluation, not a separate benchmark for every GGUF quantization. Quantized outputs may differ.

## 🧠 About the model

- Base model: [Qwen/Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B)
- Fine-tuning: LoRA r=16 / α=32, merged into the base weights
- Training set: 17,355 examples; approximately 2.3M supervised tokens
- Training compute: 2× NVIDIA Tesla T4 on Kaggle
- License: Apache-2.0

See the [original model card](https://huggingface.co/Kenvenx/Arabian-Agent-Qwen3-0.6B) for training details, evaluation tables, and known weaknesses.

## 🔐 Important safety note

This model **suggests** tool calls. It does not execute tools or enforce permissions. Your application must validate tool names and arguments, check authorization, and request confirmation for consequential actions. Never execute model-generated text directly as shell commands or code.

## 📄 License and provenance

Apache-2.0; converted to GGUF using [llama.cpp](https://github.com/ggml-org/llama.cpp). Review the upstream base-model and dataset terms for your intended use.

---

<div align="center">

**Small footprint. Local inference. Arabic-first tool routing.**

</div>
