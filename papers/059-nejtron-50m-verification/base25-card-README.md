---
license: apache-2.0
language:
- en
library_name: transformers
pipeline_tag: text-generation
datasets:
- roneneldan/TinyStories
tags:
- llama
- tinystories
- small-language-model
- base-model
---

# Nejtron-25M-Base

A small language model (24.6M parameters) trained from scratch by **Jadro ML** on [TinyStories](https://huggingface.co/datasets/roneneldan/TinyStories), a dataset of simple English children's stories. Give it the start of a story and it writes the rest.

This is a **base model**: it only continues text. It has not been taught to chat or follow instructions.

## Example

Prompt: `Once upon a time`

> Once upon a time, there was a nice cat named Tom. Tom liked to play with his friends on the ground. They would run, jump, and have fun. [...] They went home and slept. They had a nice sleep. They knew they would play again soon.

The model ends a story by itself with the `<|endoftext|>` token.

## Model details

| | |
|---|---|
| Parameters | 24.6M |
| Layout | Llama (`LlamaForCausalLM`): 6 layers, 512 hidden size, 8 attention heads, 1536 feed-forward size, RMSNorm, RoPE, SwiGLU, tied input/output embeddings |
| Context length | 512 tokens |
| Tokenizer | Our own SentencePiece BPE, 8,192 tokens, trained on TinyStories |
| Weights | fp32 (`model.safetensors`, 99 MB) |
| Made by | Jadro ML, December 2026 |

## Training

| | |
|---|---|
| Data | TinyStoriesV2-GPT4 train split (2.7M stories, 532M tokens) |
| Tokens seen | 500M (about 1 pass over the data, ~20 tokens per parameter) |
| Steps | 61,035, batch 16 x 512 tokens |
| Optimiser | AdamW (weight decay 0.1), learning rate 5e-4 with 600 warm-up steps and cosine decay to 5e-5, gradient clipping 1.0 |
| Precision | fp16 mixed precision |
| Hardware | 1x AMD Radeon RX 6800 (ROCm), 2.9 hours |
| Final validation loss | **1.192** (perplexity 3.3) on the TinyStoriesV2-GPT4 validation split |

## How to use

With `transformers` and `sentencepiece`:

```python
import sentencepiece as spm
import torch
from huggingface_hub import hf_hub_download
from transformers import LlamaForCausalLM

repo = "Jadro-ML/Nejtron-25M-Base"
model = LlamaForCausalLM.from_pretrained(repo).eval()
sp = spm.SentencePieceProcessor(model_file=hf_hub_download(repo, "tokenizer.model"))

ids = torch.tensor([sp.encode("Once upon a time")])   # no <s> at the start: the model never saw one
out = model.generate(ids, attention_mask=torch.ones_like(ids), max_new_tokens=200,
                     do_sample=True, temperature=0.8, top_k=50, eos_token_id=3, pad_token_id=3)
print(sp.decode(out[0].tolist()))
```

For llama.cpp, LM Studio, Ollama and similar, use the GGUF files in [Jadro-ML/Nejtron-25M-Base-GGUF](https://huggingface.co/Jadro-ML/Nejtron-25M-Base-GGUF).

## Limitations

- It only knows the world of simple children's stories: everyday things, animals, feelings, simple words. Prompts outside that world (facts, maths, code, other languages) get turned into a children's story, or into nonsense.
- It doesn't answer questions or follow instructions. It continues text.
- Like any language model, it can write things that don't make sense or contradict themselves, especially in long texts.
- It was trained only on English.

## Licence

The model weights and code are released under the **Apache-2.0** licence.

The training data, TinyStories, is released by its authors under the CDLA-Sharing-1.0 licence. We don't redistribute the data here.

## Credits

- **Data:** TinyStories, by Ronen Eldan and Yuanzhi Li ([paper](https://arxiv.org/abs/2305.07759), [dataset](https://huggingface.co/datasets/roneneldan/TinyStories)).
- **Model layout:** Llama ([Touvron et al., 2023](https://arxiv.org/abs/2302.13971)), built with Hugging Face [`transformers`](https://github.com/huggingface/transformers).
- **Tokenizer:** [SentencePiece](https://github.com/google/sentencepiece) BPE.
