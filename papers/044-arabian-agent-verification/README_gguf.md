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
---

# Arabian-Agent-Qwen3-0.6B-GGUF

GGUF quantizations of **[Kenvenx/Arabian-Agent-Qwen3-0.6B](https://huggingface.co/Kenvenx/Arabian-Agent-Qwen3-0.6B)** — a 0.6B Arabic-first tool-calling agent fine-tune of [Qwen/Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B).

Five quant levels ship here on purpose — from **very weak devices** (old 4-thread CPUs, Raspberry-Pi-class) up to **very strong ones** (GPUs with plenty of VRAM). Pick by memory, then verify tool-call quality on your own tasks; quantization can change outputs.

## Which quant should I use?

| File | Quant | Size | RAM/VRAM to load | For |
|---|---|---|---|---|
| `Arabian-Agent-Qwen3-0.6B-Q8_0.gguf` | Q8_0 | ~604 MB | ~1.0 GB | **Very strong devices** — near-lossless reference |
| `Arabian-Agent-Qwen3-0.6B-Q6_K.gguf` | Q6_K | ~510 MB | ~0.9 GB | Strong devices — high fidelity, small loss |
| `Arabian-Agent-Qwen3-0.6B-Q5_K_M.gguf` | Q5_K_M | ~450 MB | ~0.8 GB | Balanced quality/memory |
| `Arabian-Agent-Qwen3-0.6B-Q4_K_M.gguf` | Q4_K_M | ~373 MB | ~0.7 GB | **Default** — best speed/quality for agents |
| `Arabian-Agent-Qwen3-0.6B-Q3_K_M.gguf` | Q3_K_M | ~300 MB | ~0.6 GB | **Very weak devices** — lowest usable quality |

Sizes marked ~ are the expected llama.cpp quant sizes for this 0.6B model (exact sizes of the uploaded files are on the repo's file tree). Converted with llama.cpp from the merged bf16 weights; f16 master, no importance matrix (plain quants).

## Speed (llama.cpp b11888, llama-bench, CPU)

Measured on the same 4-thread CPU laptop used for all our releases (pp512 = prompt processing, tg128 = token generation):

<!-- SPEED_TABLE -->

> Same-machine reference from the previous release: `Qwen3-0.6B-v1-Q4_K_M` scored pp512 116.2 / tg128 28.0 tok/s. The Q4_K_M quant remains the fastest tier; Q8_0 is consistently the slowest.

## Usage

```bash
# llama.cpp — chat
llama-cli -hf Kenvenx/Arabian-Agent-Qwen3-0.6B-GGUF:Q4_K_M

# llama.cpp — OpenAI-compatible server (what agent frameworks point at)
llama-server -hf Kenvenx/Arabian-Agent-Qwen3-0.6B-GGUF:Q4_K_M --ctx-size 8192

# Ollama (Q4_K_M default)
ollama run hf.co/Kenvenx/Arabian-Agent-Qwen3-0.6B-GGUF:Q4_K_M

# LM Studio
lms get https://huggingface.co/Kenvenx/Arabian-Agent-Qwen3-0.6B-GGUF@Q4_K_M
```

### Agent prompt shape

The model was trained with Qwen3's chat template and a compact OpenClaw-style tool protocol. Minimal system prompt:

```
You are an AI agent. Use tools when needed.

Available tools:
search(query: str) -> list — search the web.

## Format
<tool>
{"name": "tool_name", "arguments": {"arg": "value"}}
</tool>

## Rules
- Only call tools that exist in Available Tools.
- Do not invent tool results; wait for the tool result message.
- Answer in the user's language.
```

Expected user turn: `ابحث لي عن أخبار الذكاء الاصطناعي في السعودية` → model answers:

```
<tool>
{"name": "search", "arguments": {"query": "أخبار الذكاء الاصطناعي في السعودية"}}
</tool>
```

**Decoding:** greedy / temperature ≤ 0.2 for tool calls. Disable thinking mode if your runtime exposes it (the model answers directly, no reasoning trace).

## Provenance

- Base: [Qwen/Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B) (Apache-2.0)
- Fine-tune: LoRA r16/α32 on 17,355 Arabic+English tool-use trajectories, 1 epoch on 2× NVIDIA Tesla T4 (Kaggle), 2 h 43 min, then **merged** into the base weights (full speed, no PeftModel overhead)
- Frozen-test results (354 rows, greedy): tool selection 0.9816 · arguments exact 0.8203 (base 0.4931) · Arabic tool selection 1.0000 · valid output 0.9972
- Full evaluation, training data provenance and limitations: see the [main model card](https://huggingface.co/Kenvenx/Arabian-Agent-Qwen3-0.6B)

## Limitations

- The model proposes tool calls; your application must validate JSON, enforce permissions and execute tools.
- 0.6B params: weak at long reasoning, dialects, and open-ended chat (some Arabic repetition at low quant levels).
- Quantization changes outputs — validate Q3_K_M especially on argument exactness before shipping it.

## License

Apache-2.0. GGUF files produced with [llama.cpp](https://github.com/ggml-org/llama.cpp).
