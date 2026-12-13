---
license: apache-2.0
language:
  - en
tags:
  - small-language-model
  - from-scratch
  - knowledge-distillation
  - on-device
pipeline_tag: text-generation
library_name: transformers
---

# MiDo-70M v4

**MiDo-70M** is a tiny language model trained **from scratch** by **UltraLabs** (SmallAICreator). It has 70.4M parameters (45.2M without the embeddings) and was trained mostly by **knowledge distillation**: it learned from the full output distributions of [SmolLM2-360M](https://huggingface.co/HuggingFaceTB/SmolLM2-360M) instead of only next-token labels.

v4 continues [v3](https://huggingface.co/SmallAICreator/MiDo-70M-v3) with **5.23B more distilled tokens**, about **16.2B tokens** in total. v1 to v3 doubled the training tokens without moving the six-task average, so v4 changed the **data**, not just the length: more fiction (Project Gutenberg), short stories, how-to guides and textbooks, aimed at MiDo's weakest benchmarks.

**Result: six-task average 42.78 for the chat model, +2.0 over v3**, with LAMBADA up 8 points.

| Folder | What it is |
|---|---|
| *(repo root)* | Same as `sft/`: the recommended chat model. `AutoModelForCausalLM.from_pretrained("SmallAICreator/MiDo-70M-v4")` loads it. |
| `sft/` | Chat model after SFT, before DPO. **Best for chatting:** see the note under Limitations. |
| `final/` | Chat model after SFT and DPO (six-task avg **42.78**). |
| `pretrain-final/` | Base model after pretraining only (six-task avg 41.80). |
| `init-v3-base/` | The v3 base weights v4 started from. |

## Model details

| | |
|---|---|
| Architecture | Qwen3-style decoder: 15 layers, hidden size 512, FFN 1536, 8 query heads / 2 KV heads (head dim 64), RoPE, tied embeddings |
| Parameters | 70.4M (45.2M non-embedding) |
| Context | 2,048 tokens |
| Teacher | SmolLM2-360M (logit distillation) |
| Training tokens | ~16.2B in total (v1 5.70B + v3 5.24B + v4 5.23B) |
| v4 data mix | Web, DCLM, Cosmopedia, Wikipedia, Gutenberg fiction, Cosmopedia stories, WikiHow, textbooks (OpenStax, Stanford, Khan Academy), a little math, code and a fact bank |
| Chat tuning | SFT (420 steps), then DPO (3,581 steps: hh-rlhf, PKU-SafeRLHF) |
| Chat format | ChatML: `<\|im_start\|>user ... <\|im_end\|>` then `<\|im_start\|>assistant` |
| Compute | One Kaggle TPU v5e-8 session, 7.3 hours |

Benchmark hygiene: no benchmark questions were trained on. 8-word-shingle overlap between the training sources and benchmark test text is tiny (highest: WikiHow vs HellaSwag, 0.035%), and WikiHow documents with more than 2 HellaSwag shingle hits were dropped during training.

## Benchmarks

All scores use [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness) 0.4.13, zero-shot, fp32, max length 2048, batch size 8, and the full test sets.

| Task (metric) | Pythia-70M | MiDo v3 Base | MiDo v3 Chat | **MiDo v4 Base** | **MiDo v4 Chat** |
|---|---|---|---|---|---|
| ARC-Easy (acc_norm) | 35.23 | 42.21 | **46.34** | 43.27 | 44.53 |
| ARC-Challenge (acc_norm) | 21.93 | **27.82** | 26.45 | 27.22 | 27.13 |
| HellaSwag (acc_norm) | 27.38 | 31.58 | 32.14 | 33.32 | **34.41** |
| LAMBADA OpenAI (acc) | 22.71 | 29.01 | 26.68 | **35.20** | 34.85 |
| PIQA (acc_norm) | 59.19 | 59.96 | 63.22 | 60.66 | **64.09** |
| Winogrande (acc) | **52.96** | 50.51 | 49.72 | 51.14 | 51.70 |
| **Six-task average** | 36.57 | 40.18 | 40.76 | 41.80 | **42.78** |
| SciQ (acc) | 64.00 | **76.30** | 74.60 | 74.50 | 73.10 |
| BLiMP (acc) | 74.16 | 77.43 | 77.08 | **79.65** | 77.28 |
| LAMBADA standard (acc) | – | – | – | **21.73** | 16.92 |
| WikiText (bits per byte, lower is better) | – | **0.957** | 1.056 | 0.979 | 1.104 |

- v4's new data paid off on language and common-sense tasks: **LAMBADA +8.2** and **HellaSwag +2.3** (chat vs chat), WinoGrande +2.0. ARC-Easy and SciQ dipped slightly, as v4 cut math, code and facts to make room for fiction.
- Unusually, the **chat model scores higher than the base** (42.78 vs 41.80): SFT and DPO lifted PIQA by 3.4 and cost only 0.35 on LAMBADA.
- For reference, random guessing averages 29.2 on the six tasks, and SmolLM2-135M (twice the size, ~2T tokens) averages 49.3.

### vs Falcon-H1-Tiny-90M (TII's reported numbers)

TII has not published ARC-Easy for [Falcon-H1-Tiny-90M](https://huggingface.co/tiiuae/Falcon-H1-Tiny-90M-Base), so this compares the five tasks they report, using the numbers from their [technical blog post](https://tiiuae-tiny-h1-blogpost.hf.space/). Their settings (shot count, harness) are not stated, and their ARC-Challenge figure is plain accuracy, so treat this as a rough guide rather than a controlled comparison.

| Task | Falcon-H1-Tiny-90M Base | Falcon-H1-Tiny-90M Instruct | **MiDo-70M v4 Chat** |
|---|---|---|---|
| ARC-Challenge | 24.40 (acc) | 23.89 (acc) | **27.13** (acc_norm) |
| HellaSwag (acc_norm) | **37.52** | 36.53 | 34.41 |
| LAMBADA OpenAI (acc) | **35.08** | 34.46 | 34.85 |
| PIQA (acc_norm) | **65.13** | 63.32 | 64.09 |
| Winogrande (acc) | 51.30 | 50.59 | **51.70** |
| **Five-task average** | **42.69** | 41.76 | 42.44 |
| Parameters | 90M | 90M | **70M** |
| Training tokens | ~800B | ~800B | **~16B** |

## Use it

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
tok = AutoTokenizer.from_pretrained("SmallAICreator/MiDo-70M-v4")
model = AutoModelForCausalLM.from_pretrained("SmallAICreator/MiDo-70M-v4")
msgs = [{"role": "user", "content": "What do bees make?"}]
ids = tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt")
out = model.generate(ids, max_new_tokens=80, do_sample=True, temperature=0.5, top_p=0.9, repetition_penalty=1.15)
print(tok.decode(out[0][ids.shape[1]:], skip_special_tokens=True))
```

- This loads the SFT chat model at the root. Add `subfolder="final"` for the DPO model, or `subfolder="pretrain-final"` for the base model.
- To use the **base** model, give it a plain prompt such as `Q: What do bees make?\nA:` instead of the chat format.
- Suggested sampling: temperature 0.5, top-p 0.9, repeat penalty 1.15.

## Limitations

- It's a 70M model. It makes up facts, gets multi-step math wrong and writes shaky code.
- **The DPO model (`final/`) over-corrected on safety.** With a system prompt, it often drifts into "as an AI, I can't..." disclaimers even for a simple "hi". The SFT model (`sft/`, repo root) answers normally, so use it for chatting.
- It mostly ignores custom system prompts.
- English only.

## Credits and license

Made by **SmallAICreator** · **UltraLabs**. Released under Apache-2.0. Teacher model: SmolLM2-360M (Apache-2.0). Some training data has its own license, such as WikiHow (CC BY-NC-SA 3.0) and PKU-SafeRLHF (CC BY-NC 4.0); check those if you plan commercial use.
