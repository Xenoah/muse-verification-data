---
license: apache-2.0
language:
- en
base_model: Jadro-ML/Nejtron-100M-Instruct
pipeline_tag: text-generation
tags:
- gguf
- llama.cpp
- tinystories
- small-language-model
- chat
- instruct
---

# Nejtron-100M-Instruct (GGUF)

GGUF files of [Jadro-ML/Nejtron-100M-Instruct](https://huggingface.co/Jadro-ML/Nejtron-100M-Instruct), for llama.cpp and the apps built on it (LM Studio, Ollama and others).

Nejtron-100M-Instruct is a small chat model (105.4M parameters) made by **Jadro ML**: a model trained from scratch on simple children's stories, then fine-tuned on about 20,000 simple English chats. It can say hello, answer simple questions, give simple advice and tell short stories. See the [main model page](https://huggingface.co/Jadro-ML/Nejtron-100M-Instruct) for examples and training details.

## Files

| File | Bits per weight | Size | Notes |
|---|---|---|---|
| `Nejtron-100M-Instruct-F16.gguf` | 16.0 | 211.1 MB | **Recommended.** Half precision, same quality as the original |
| `Nejtron-100M-Instruct-Q8_0.gguf` | 8.5 | 112.3 MB | **Recommended.** Nearly the same quality, about half the size |
| `Nejtron-100M-Instruct-Q6_K.gguf` | 6.6 | 86.7 MB |  |
| `Nejtron-100M-Instruct-Q5_K_M.gguf` | 5.7 | 75.3 MB | **Recommended.** A good middle ground |
| `Nejtron-100M-Instruct-Q5_K_S.gguf` | 5.6 | 73.6 MB |  |
| `Nejtron-100M-Instruct-Q5_1.gguf` | 6.1 | 79.8 MB |  |
| `Nejtron-100M-Instruct-Q5_0.gguf` | 5.6 | 73.7 MB |  |
| `Nejtron-100M-Instruct-Q4_K_M.gguf` | 4.9 | 64.5 MB | **Recommended.** The usual 4-bit choice |
| `Nejtron-100M-Instruct-Q4_K_S.gguf` | 4.7 | 61.7 MB |  |
| `Nejtron-100M-Instruct-Q4_1.gguf` | 5.1 | 67.4 MB |  |
| `Nejtron-100M-Instruct-Q4_0.gguf` | 4.7 | 61.3 MB |  |
| `Nejtron-100M-Instruct-IQ4_NL.gguf` | 4.6 | 61.2 MB |  |
| `Nejtron-100M-Instruct-IQ4_XS.gguf` | 4.4 | 58.1 MB |  |
| `Nejtron-100M-Instruct-Q3_K_L.gguf` | 4.4 | 58.0 MB |  |
| `Nejtron-100M-Instruct-Q3_K_M.gguf` | 4.0 | 53.3 MB |  |
| `Nejtron-100M-Instruct-Q3_K_S.gguf` | 3.6 | 48.0 MB |  |
| `Nejtron-100M-Instruct-IQ3_M.gguf` | 3.8 | 50.4 MB |  |
| `Nejtron-100M-Instruct-IQ3_S.gguf` | 3.6 | 48.0 MB |  |
| `Nejtron-100M-Instruct-IQ3_XS.gguf` | 3.5 | 45.6 MB |  |
| `Nejtron-100M-Instruct-IQ3_XXS.gguf` | 3.2 | 41.9 MB |  |
| `Nejtron-100M-Instruct-Q2_K.gguf` | 3.2 | 41.9 MB |  |
| `Nejtron-100M-Instruct-Q2_K_S.gguf` | 2.9 | 38.3 MB |  |
| `Nejtron-100M-Instruct-Q2_0.gguf` | 2.5 | 33.3 MB | Broken: word salad |
| `Nejtron-100M-Instruct-IQ2_M.gguf` | 2.9 | 38.3 MB |  |
| `Nejtron-100M-Instruct-IQ2_S.gguf` | 2.7 | 35.8 MB |  |
| `Nejtron-100M-Instruct-IQ2_XS.gguf` | 2.6 | 33.6 MB |  |
| `Nejtron-100M-Instruct-IQ2_XXS.gguf` | 2.3 | 30.9 MB | Still chats, but starts to mix up small facts |
| `Nejtron-100M-Instruct-IQ1_M.gguf` | 2.1 | 27.7 MB | Writes sentences, but often forgets who it is |
| `Nejtron-100M-Instruct-IQ1_S.gguf` | 2.0 | 25.8 MB | Writes sentences, but often forgets who it is |
| `Nejtron-100M-Instruct-Q1_0.gguf` | 1.5 | 19.4 MB | Broken: repeats one word over and over |

The four **recommended** files are the ones to use. The rest are here for fun and for comparison: every quantisation type llama.cpp offers, down to 1-bit. The token table is kept at higher precision in all of them, and in a model this small that table is a big share of the weights, so the bits per weight stay higher than the type's name suggests. In a quick test, everything down to IQ2_XXS still chatted properly; IQ1_M and IQ1_S still write sentences but lose track of who they are ("I am the Mosk Cloud"); Q2_0 and Q1_0 are broken. The quantised files (except F16 and Q8_0, which don't use it) were made with an importance matrix computed on 1,500 of the training chats.

The files include the chat template and stop at the end of each reply (`<|end|>`). They don't add a `<s>` token in front of the prompt, which is how the model was trained.

## How to use

Chat in the terminal:

```
llama-cli -m Nejtron-100M-Instruct-Q8_0.gguf --jinja
```

Or as a local server with a chat page and an OpenAI-style API:

```
llama-server -m Nejtron-100M-Instruct-Q8_0.gguf --jinja
```

The chat format, if you build prompts yourself:

```
<|user|>Who are you?<|end|><|assistant|>
```

There is no system prompt.

## Licence

Apache-2.0, like the original model. The base model's training data, TinyStories (by Ronen Eldan and Yuanzhi Li, [paper](https://arxiv.org/abs/2305.07759)), is under CDLA-Sharing-1.0. The chats were generated with Qwen3.5-9B (Apache-2.0).

Converted with [llama.cpp](https://github.com/ggml-org/llama.cpp)'s `convert_hf_to_gguf.py` and `llama-quantize`.
