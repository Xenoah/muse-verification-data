---
license: apache-2.0
language:
- en
base_model: Jadro-ML/Nejtron-50M-Base
pipeline_tag: text-generation
tags:
- gguf
- llama.cpp
- tinystories
- small-language-model
---

# Nejtron-50M-Base (GGUF)

GGUF files of [Jadro-ML/Nejtron-50M-Base](https://huggingface.co/Jadro-ML/Nejtron-50M-Base), for llama.cpp and the apps built on it (LM Studio, Ollama and others).

Nejtron-50M-Base is a small language model (51.9M parameters) trained from scratch by **Jadro ML** on [TinyStories](https://huggingface.co/datasets/roneneldan/TinyStories), simple English children's stories. It's a **base model**: give it the start of a story and it writes the rest. It doesn't chat or follow instructions. See the [main model page](https://huggingface.co/Jadro-ML/Nejtron-50M-Base) for the training details.

## Files

| File | Bits per weight | Size | Notes |
|---|---|---|---|
| `Nejtron-50M-Base-F16.gguf` | 16.0 | 104.1 MB | **Recommended.** Half precision, same quality as the original |
| `Nejtron-50M-Base-Q8_0.gguf` | 8.5 | 55.4 MB | **Recommended.** Nearly the same quality, about half the size |
| `Nejtron-50M-Base-Q6_K.gguf` | 6.6 | 42.8 MB |  |
| `Nejtron-50M-Base-Q5_K_M.gguf` | 5.7 | 37.3 MB | **Recommended.** A good middle ground |
| `Nejtron-50M-Base-Q5_K_S.gguf` | 5.6 | 36.5 MB |  |
| `Nejtron-50M-Base-Q5_1.gguf` | 6.1 | 39.5 MB |  |
| `Nejtron-50M-Base-Q5_0.gguf` | 5.6 | 36.6 MB |  |
| `Nejtron-50M-Base-Q4_K_M.gguf` | 4.9 | 32.2 MB | **Recommended.** The usual 4-bit choice |
| `Nejtron-50M-Base-Q4_K_S.gguf` | 4.7 | 30.8 MB |  |
| `Nejtron-50M-Base-Q4_1.gguf` | 5.1 | 33.5 MB |  |
| `Nejtron-50M-Base-Q4_0.gguf` | 4.7 | 30.6 MB |  |
| `Nejtron-50M-Base-IQ4_NL.gguf` | 4.7 | 30.5 MB |  |
| `Nejtron-50M-Base-IQ4_XS.gguf` | 4.4 | 29.0 MB |  |
| `Nejtron-50M-Base-Q3_K_L.gguf` | 4.4 | 28.9 MB |  |
| `Nejtron-50M-Base-Q3_K_M.gguf` | 4.1 | 26.7 MB |  |
| `Nejtron-50M-Base-Q3_K_S.gguf` | 3.7 | 24.2 MB |  |
| `Nejtron-50M-Base-IQ3_M.gguf` | 3.9 | 25.3 MB |  |
| `Nejtron-50M-Base-IQ3_S.gguf` | 3.7 | 24.2 MB |  |
| `Nejtron-50M-Base-IQ3_XS.gguf` | 3.5 | 23.0 MB |  |
| `Nejtron-50M-Base-IQ3_XXS.gguf` | 3.2 | 21.1 MB |  |
| `Nejtron-50M-Base-Q2_K.gguf` | 3.2 | 21.2 MB |  |
| `Nejtron-50M-Base-Q2_K_S.gguf` | 3.0 | 19.5 MB |  |
| `Nejtron-50M-Base-Q2_0.gguf` | 2.6 | 17.1 MB |  |
| `Nejtron-50M-Base-IQ2_M.gguf` | 2.9 | 19.3 MB |  |
| `Nejtron-50M-Base-IQ2_S.gguf` | 2.8 | 18.1 MB |  |
| `Nejtron-50M-Base-IQ2_XS.gguf` | 2.6 | 17.1 MB |  |
| `Nejtron-50M-Base-IQ2_XXS.gguf` | 2.4 | 15.8 MB |  |
| `Nejtron-50M-Base-IQ1_M.gguf` | 2.2 | 14.2 MB |  |
| `Nejtron-50M-Base-IQ1_S.gguf` | 2.0 | 13.3 MB |  |
| `Nejtron-50M-Base-Q1_0.gguf` | 1.6 | 10.4 MB | Broken: repeats one word over and over |

The four **recommended** files are the ones to use. The rest are here for fun and for comparison: every quantisation type llama.cpp offers, down to 1-bit. The token table is kept at higher precision in all of them, and in a model this small that table is a big share of the weights, so the bits per weight stay higher than the type's name suggests. In a quick test, everything down to IQ1_S still wrote a readable story; only Q1_0 broke. The quantised files (except F16 and Q8_0, which don't use it) were made with an importance matrix computed on TinyStories training text.

The files stop at the end of a story (`<|endoftext|>`) and don't add a `<s>` token in front of the prompt, which is how the model was trained.

## How to use

```
llama-completion -m Nejtron-50M-Base-F16.gguf -p "Once upon a time" -n 300 -no-cnv
```

`-no-cnv` keeps llama.cpp in plain "continue the text" mode. This is a base model, so chat mode doesn't make sense for it.

## Licence

Apache-2.0, like the original model. The training data, TinyStories (by Ronen Eldan and Yuanzhi Li, [paper](https://arxiv.org/abs/2305.07759)), is under CDLA-Sharing-1.0.

Converted with [llama.cpp](https://github.com/ggml-org/llama.cpp)'s `convert_hf_to_gguf.py` and `llama-quantize`.
