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

# Nejtron-50M-Base

A small language model (51.9M parameters) trained from scratch by **Jadro ML** on [TinyStories](https://huggingface.co/datasets/roneneldan/TinyStories), a dataset of simple English children's stories. Give it the start of a story and it writes the rest.

Same tokenizer, data and training recipe as [Nejtron-25M-Base](https://huggingface.co/Jadro-ML/Nejtron-25M-Base), with more than twice the layers and twice the training text.

This is a **base model**: it only continues text. It has not been taught to chat or follow instructions.

## Example

Prompt: `Once upon a time`

> Once upon a time, there was a little girl named Lily. She had a favorite notebook that she liked to draw in. One day, she took it outside to play. While playing, she put her notebook down on the grass. A big wind came and blew her notebook away. Lily was very sad and cried, "Oh no! My notebook! I need to catch it!" [...]

The model ends a story by itself with the `<|endoftext|>` token.

## Model details

| | |
|---|---|
| Parameters | 51.9M |
| Layout | Llama (`LlamaForCausalLM`): 14 layers, 512 hidden size, 8 attention heads, 1536 feed-forward size, RMSNorm, RoPE, SwiGLU, tied input/output embeddings |
| Context length | 512 tokens |
| Tokenizer | Our own SentencePiece BPE, 8,192 tokens, trained on TinyStories |
| Weights | fp32 (`model.safetensors`, 208 MB) |
| Made by | Jadro ML, December 2026 |

## Training

| | |
|---|---|
| Data | TinyStoriesV2-GPT4 train split (2.7M stories, 532M tokens) |
| Tokens seen | 1.04B (about 2 passes over the data, ~20 tokens per parameter) |
| Steps | 126,953, batch 16 x 512 tokens |
| Optimiser | AdamW (weight decay 0.1), learning rate 5e-4 with 1,000 warm-up steps and cosine decay to 5e-5, gradient clipping 1.0 |
| Precision | fp16 mixed precision |
| Hardware | 1x AMD Radeon RX 9060 XT (ROCm), 19.7 hours |
| Final validation loss | **1.068** (perplexity 2.9) on the TinyStoriesV2-GPT4 validation split |

## How to use

With `transformers` and `sentencepiece`:

```python
import sentencepiece as spm
import torch
from huggingface_hub import hf_hub_download
from transformers import LlamaForCausalLM

repo = "Jadro-ML/Nejtron-50M-Base"
model = LlamaForCausalLM.from_pretrained(repo).eval()
sp = spm.SentencePieceProcessor(model_file=hf_hub_download(repo, "tokenizer.model"))

ids = torch.tensor([sp.encode("Once upon a time")])   # no <s> at the start: the model never saw one
out = model.generate(ids, attention_mask=torch.ones_like(ids), max_new_tokens=200,
                     do_sample=True, temperature=0.8, top_k=50, eos_token_id=3, pad_token_id=3)
print(sp.decode(out[0].tolist()))
```

For llama.cpp, LM Studio, Ollama and similar, use the GGUF files in [Jadro-ML/Nejtron-50M-Base-GGUF](https://huggingface.co/Jadro-ML/Nejtron-50M-Base-GGUF).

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
