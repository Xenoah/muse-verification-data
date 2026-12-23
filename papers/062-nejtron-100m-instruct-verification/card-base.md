---
license: apache-2.0
language:
- en
library_name: transformers
pipeline_tag: text-generation
base_model: Jadro-ML/Nejtron-100M-Base
tags:
- llama
- tinystories
- small-language-model
- chat
- instruct
---

# Nejtron-100M-Instruct

A small chat model (105.4M parameters) made by **Jadro ML**. It is [Nejtron-100M-Base](https://huggingface.co/Jadro-ML/Nejtron-100M-Base), a model trained from scratch on simple children's stories, fine-tuned on about 20,000 simple English chats. It can say hello, answer simple questions, give simple advice, tell short stories, and say when something is too hard for it.

| Model | Parameters | Base model val loss (stories) | Instruct val loss (chats) |
|---|---|---|---|
| [Nejtron-25M-Instruct](https://huggingface.co/Jadro-ML/Nejtron-25M-Instruct) | 24.6M | 1.192 | 1.695 |
| [Nejtron-50M-Instruct](https://huggingface.co/Jadro-ML/Nejtron-50M-Instruct) | 51.9M | 1.068 | 1.540 |
| **Nejtron-100M-Instruct** | **105.4M** | **1.004** | **1.483** |

The two losses measure different things (stories vs. Nejtron's chat replies), so compare them only within a column.

"Instruct" means it was trained to answer in a chat. It handles short, simple requests, not long or complicated instructions.

## Examples

Sampled with temperature 0.7, one try each:

**User:** Hello.  
**Nejtron:** Hello. How can I help you today?

**User:** Who are you?  
**Nejtron:** I am Nejtron, a small language model made by Jadro ML.

**User:** How big are you?  
**Nejtron:** I am small. I have about 100 million parameters, so I can run on a normal computer.

**User:** Why is the sky blue?  
**Nejtron:** Sunlight goes through the air and hits tiny particles. The blue part of the light bounces off them and reaches our eyes first. That is why the sky looks blue.

**User:** What is 3,847 times 29?  
**Nejtron:** I can't do sums that big. I am a very small model, so I only manage simple things. A calculator will give you the right answer.

**User:** Can you tell me a short story about owls?<br>
**Nejtron:** Once there was a little owl named Owl. Owl wanted to find the sweetest berry in the forest. He flew past the tall trees and the quiet pond. He saw a shiny red berry on a high branch. But the branch was too high for him to reach. [...] The bird said, 'I will help you.' The bird flew up and pushed the berry down. [...]

Owls were held out of the training chats on purpose, so this story is new to the model.

## Chat format

```
<|user|>Who are you?<|end|><|assistant|>I am Nejtron, a small language model made by Jadro ML.<|end|>
```

Each turn is a start token (`<|user|>` = 5, `<|assistant|>` = 6), the text, and `<|end|>` (7). To get a reply, end the prompt with `<|assistant|>`; the model stops by itself with `<|end|>`. There is no system prompt, and no `<s>` at the start. The chat template is included in `tokenizer_config.json` and in the GGUF files.

## Model details

| | |
|---|---|
| Parameters | 105.4M |
| Layout | Llama (`LlamaForCausalLM`): 14 layers, 768 hidden size, 12 attention heads, 2048 feed-forward size, RMSNorm, RoPE, SwiGLU, tied input/output embeddings |
| Context length | 512 tokens (the whole chat, all turns together) |
| Tokenizer | Our own SentencePiece BPE, 8,192 tokens, trained on TinyStories |
| Weights | fp32 (`model.safetensors`, 422 MB) |
| Fine-tuned from | [Nejtron-100M-Base](https://huggingface.co/Jadro-ML/Nejtron-100M-Base) |
| Made by | Jadro ML, December 2026 |

## Training

| | |
|---|---|
| Chats | 18,655 generated chats + 332 hand-written ones (each used 4 times), 19,983 in all, 2.0M tokens |
| Generated chats | Written by [Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B) (Q4_K_M, run locally in llama.cpp). Each request got a random kind of chat (question, small talk, story, advice, "I don't know", greeting), a topic, two common TinyStories words and a number of turns. Then filtered: duplicates, chats where Nejtron talked as if it were a person, chats with 3+ questions from Nejtron in a row and a few other faults were removed (21,386 → 19,915) |
| Hand-written chats | Who Nejtron is, who made it, its size, its favourites, what it can't do, polite answers to rude or harmful requests, and a few trick questions (the seahorse emoji, the r's in "strawberry") |
| Held out | Every chat about owls, kites, the library or brushing teeth (876 chats), kept for testing |
| Loss | Only on Nejtron's replies (and their `<|end|>`); the user's turns are context only |
| Steps | 835: 3 passes over the data, batch 16 x 512 tokens, whole chats packed into each row |
| Optimiser | AdamW (weight decay 0.1), learning rate 1e-4 with 30 warm-up steps and cosine decay to 1e-5, gradient clipping 1.0 |
| Precision | fp16 mixed precision |
| Hardware | 1x AMD Radeon RX 6800 (ROCm), 8.6 minutes |
| Final validation loss | **1.483** on 387 chats it didn't train on (reply tokens only) |

The validation loss was lowest (1.434) at the end of the second pass, then rose to 1.48 in the third pass while the training loss kept falling: the model began to memorise its training chats. We kept the final model, because its answers were as good or better in our tests, but two passes would probably have been enough.

## How to use

With `transformers` and `sentencepiece`:

```python
import sentencepiece as spm
import torch
from huggingface_hub import hf_hub_download
from transformers import LlamaForCausalLM

repo = "Jadro-ML/Nejtron-100M-Instruct"
model = LlamaForCausalLM.from_pretrained(repo).eval()
sp = spm.SentencePieceProcessor(model_file=hf_hub_download(repo, "tokenizer.model"))
ENDOFTEXT, USER, ASSISTANT, END = 3, 5, 6, 7

def chat(messages):
    # each message is encoded on its own, and the special tokens go in by their IDs
    ids = []
    for m in messages:
        ids += [USER if m["role"] == "user" else ASSISTANT] + sp.encode(m["content"]) + [END]
    ids.append(ASSISTANT)
    x = torch.tensor([ids])
    out = model.generate(x, attention_mask=torch.ones_like(x), max_new_tokens=200, do_sample=True,
                         temperature=0.7, top_k=50, eos_token_id=END, pad_token_id=ENDOFTEXT)
    return sp.decode([t for t in out[0, len(ids):].tolist() if t != END])

print(chat([{"role": "user", "content": "Who are you?"}]))
```

For more turns, add the reply as `{"role": "assistant", "content": ...}` and the next question after it.

For llama.cpp, LM Studio, Ollama and similar, use the GGUF files in [Jadro-ML/Nejtron-100M-Instruct-GGUF](https://huggingface.co/Jadro-ML/Nejtron-100M-Instruct-GGUF).

## Limitations

- It is very small. It often sounds sure of itself while being wrong, especially on facts, science and anything unusual. Don't rely on what it says.
- Its world is mostly the world of simple children's stories: everyday things, animals, feelings, simple words.
- It can't do maths beyond tiny sums, write code, or know anything about the news, the time or the weather. It is trained to say so, but it doesn't always notice.
- The whole chat must fit in 512 tokens, so long chats lose their start.
- English only.

## Licence

The model weights are released under the **Apache-2.0** licence.

The base model was trained on TinyStories (CDLA-Sharing-1.0). The chats were generated with Qwen3.5-9B (Apache-2.0). We don't redistribute either dataset here.

## Credits

- **Base data:** TinyStories, by Ronen Eldan and Yuanzhi Li ([paper](https://arxiv.org/abs/2305.07759), [dataset](https://huggingface.co/datasets/roneneldan/TinyStories)).
- **Chat generator:** [Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B) by the Qwen team, run with [llama.cpp](https://github.com/ggml-org/llama.cpp).
- **Model layout:** Llama ([Touvron et al., 2023](https://arxiv.org/abs/2302.13971)), built with Hugging Face [`transformers`](https://github.com/huggingface/transformers).
- **Tokenizer:** [SentencePiece](https://github.com/google/sentencepiece) BPE.
