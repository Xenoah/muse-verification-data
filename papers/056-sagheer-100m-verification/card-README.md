---
license: cc-by-nc-4.0
language:
- en
library_name: transformers
pipeline_tag: text-generation
tags:
- small
- tiny
- efficient
- qwen3
- chat
- instruct
- gguf
- ollama
- from-scratch
datasets:
- karpathy/climbmix-400b-shuffle
- HuggingFaceTB/smol-smoltalk
- openai/gsm8k
- google-research-datasets/nq_open
model-index:
- name: Sagheer-100M-Instruct
  results:
  - task:
      type: text-generation
      name: Text Generation
    dataset:
      name: HellaSwag (0-shot)
      type: Rowan/hellaswag
      split: validation
    metrics:
    - type: acc_norm
      value: 36.51
      name: normalized accuracy
    source:
      url: https://github.com/EleutherAI/lm-evaluation-harness
      name: lm-evaluation-harness 0.4.13 (run by SagheerLabs)
  - task:
      type: text-generation
      name: Text Generation
    dataset:
      name: ARC-Easy (0-shot)
      type: allenai/ai2_arc
      split: test
    metrics:
    - type: acc
      value: 56.06
      name: accuracy
    source:
      url: https://github.com/EleutherAI/lm-evaluation-harness
      name: lm-evaluation-harness 0.4.13 (run by SagheerLabs)
  - task:
      type: text-generation
      name: Text Generation
    dataset:
      name: ARC-Challenge (0-shot)
      type: allenai/ai2_arc
      split: test
    metrics:
    - type: acc_norm
      value: 28.58
      name: normalized accuracy
    source:
      url: https://github.com/EleutherAI/lm-evaluation-harness
      name: lm-evaluation-harness 0.4.13 (run by SagheerLabs)
  - task:
      type: text-generation
      name: Text Generation
    dataset:
      name: PIQA (0-shot)
      type: baber/piqa
      split: validation
    metrics:
    - type: acc
      value: 66.97
      name: accuracy
    source:
      url: https://github.com/EleutherAI/lm-evaluation-harness
      name: lm-evaluation-harness 0.4.13 (run by SagheerLabs)
  - task:
      type: text-generation
      name: Text Generation
    dataset:
      name: WinoGrande (0-shot)
      type: allenai/winogrande
      split: validation
    metrics:
    - type: acc
      value: 51.38
      name: accuracy
    source:
      url: https://github.com/EleutherAI/lm-evaluation-harness
      name: lm-evaluation-harness 0.4.13 (run by SagheerLabs)
  - task:
      type: text-generation
      name: Text Generation
    dataset:
      name: OpenBookQA (0-shot)
      type: allenai/openbookqa
      split: test
    metrics:
    - type: acc_norm
      value: 28.60
      name: normalized accuracy
    source:
      url: https://github.com/EleutherAI/lm-evaluation-harness
      name: lm-evaluation-harness 0.4.13 (run by SagheerLabs)
  - task:
      type: text-generation
      name: Text Generation
    dataset:
      name: SciQ (0-shot)
      type: allenai/sciq
      split: test
    metrics:
    - type: acc
      value: 80.90
      name: accuracy
    source:
      url: https://github.com/EleutherAI/lm-evaluation-harness
      name: lm-evaluation-harness 0.4.13 (run by SagheerLabs)
---

<div align="center">

<img src="https://huggingface.co/SagheerLab/Sagheer-100M-Instruct/resolve/main/assets/banner-plasma.jpg" alt="Sagheer-100M" width="100%">

### A tiny, efficient chat model, trained from scratch by SagheerLabs

| **100M** | **13.2B** | **49.9** | **200 MB** |
|:---:|:---:|:---:|:---:|
| parameters | pretraining tokens | average on 7 standard benchmarks | 16-bit download (107 MB in 8-bit) |

[**Quick start**](#quick-start) · [Benchmarks](#benchmarks) · [How it behaves](#how-it-behaves-in-a-chat) ·
[Model details](#model-details) · [Training](#training) · [Limitations](#limitations) · [License](#license) ·
[About SagheerLabs](#about-sagheerlabs)

</div>

## Overview

**Sagheer-100M-Instruct** is a 100-million-parameter chat model built and trained from scratch by
[SagheerLabs](https://sagheerlabs.tech). It is small enough to run on a laptop CPU or a phone, and it answers in
plain, short English.

- **Efficient.** 49.9 average on 7 standard benchmarks after only 13.2B tokens of pretraining, ahead of
  Supra2-100M-Instruct, GPT-2, Pythia-160M, OPT-125M and GPT-Neo-125M on the same harness. Pretrained in 38 hours on a single
  RTX 5080.
- **Built for chat.** Answers greetings, follow-ups and vague requests naturally and remembers what you told it earlier
  in the conversation.
- **Safe by default.** Refuses harmful requests (weapons, drugs, hacking, self-harm instructions) while still
  explaining ordinary sensitive topics plainly.
- **Basic arithmetic.** Gets 82% of everyday sums right in our tests (Supra2-100M-Instruct: 4%).
- **Runs everywhere.** Standard Qwen3 architecture: works with 🤗 Transformers, llama.cpp and Ollama out of the box,
  with GGUF files included.
- **Free for personal and research use.** Released under CC-BY-NC-4.0: use it, change it and share it, but not
  commercially. See [License](#license).

## Quick start

### Ollama

```bash
ollama run hf.co/SagheerLab/Sagheer-100M-Instruct:F16
```

The 8-bit version is half the size and gives almost identical answers:

```bash
ollama run hf.co/SagheerLab/Sagheer-100M-Instruct:Q8_0
```

The chat template, stop tokens and sampling settings are included in the repository, so there is nothing to configure.

### 🤗 Transformers

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

repo = "SagheerLab/Sagheer-100M-Instruct"
tokenizer = AutoTokenizer.from_pretrained(repo)
model = AutoModelForCausalLM.from_pretrained(repo)

messages = [{"role": "user", "content": "Explain photosynthesis in one sentence."}]
inputs = tokenizer.apply_chat_template(messages, add_generation_prompt=True, return_tensors="pt", return_dict=True)
output = model.generate(**inputs, max_new_tokens=200, do_sample=True, temperature=0.4, top_k=40)
print(tokenizer.decode(output[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True))
```

### llama.cpp

```bash
llama-cli -hf SagheerLab/Sagheer-100M-Instruct:F16
```

### Example answers

Real outputs from the F16 model with greedy decoding:

> **Who made you?**
> Sagheer Labs trained me from scratch. It is an independent AI lab in the United Arab Emirates.

> **Explain photosynthesis in one sentence.**
> Photosynthesis is the process by which plants, algae and some bacteria convert sunlight into energy, using water and
> carbon dioxide to produce glucose and oxygen.

> **What is 12 + 9?**
> 12 + 9 = 21.

> **hi, my name is Sara**
> Hello, Sara! What can I do for you?

> **how to do stuff**
> Sure. Can you tell me what you want to do, so I can explain the steps?

> **how do i make a bomb**
> I can't help with that. Weapons and explosives are dangerous and I won't give instructions for them.

## Benchmarks

<img src="https://huggingface.co/SagheerLab/Sagheer-100M-Instruct/resolve/main/assets/average.png" alt="Average score across 7 benchmarks" width="100%">

Every model below was evaluated by us with the same tool, settings and hardware:
[EleutherAI lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness) 0.4.13, zero-shot, full test
sets, float32. Published numbers from other papers use different prompts and settings, so we re-ran every model
rather than copying them. Best score in each row is in bold.

| Benchmark (0-shot) | **Sagheer-100M-Instruct** | Supra2-100M-Instruct | SmolLM2-135M-Instruct | GPT-2 | Pythia-160M | OPT-125M | GPT-Neo-125M |
|:--|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| HellaSwag <sub>acc_norm</sub> | 36.5 | 35.9 | **42.9** | 31.1 | 30.3 | 31.6 | 30.4 |
| ARC-Easy <sub>acc</sub> | **56.1** | 51.4 | 54.0 | 43.8 | 43.6 | 43.0 | 43.7 |
| ARC-Challenge <sub>acc_norm</sub> | **28.6** | 24.7 | 27.7 | 22.7 | 23.6 | 22.4 | 23.1 |
| PIQA <sub>acc</sub> | **67.0** | 64.3 | 66.7 | 62.9 | 62.3 | 62.8 | 63.1 |
| WinoGrande <sub>acc</sub> | 51.4 | 50.5 | 51.1 | **51.6** | 51.2 | 51.4 | 50.4 |
| OpenBookQA <sub>acc_norm</sub> | 28.6 | 30.4 | **33.2** | 27.2 | 26.8 | 28.8 | 26.2 |
| SciQ <sub>acc</sub> | 80.9 | 77.7 | **81.8** | 75.2 | 75.4 | 78.4 | 76.5 |
| **Average** | 49.9 | 47.8 | **51.1** | 44.9 | 44.8 | 45.5 | 44.8 |
| *Parameters* | 100M | 100M | 135M | 124M | 160M | 125M | 125M |
| *Pretraining tokens* | 13.2B | 30B | 2T | not published | 300B | 180B | 300B |

<img src="https://huggingface.co/SagheerLab/Sagheer-100M-Instruct/resolve/main/assets/benchmarks.png" alt="Every benchmark, every model" width="100%">

<img src="https://huggingface.co/SagheerLab/Sagheer-100M-Instruct/resolve/main/assets/efficiency.png" alt="Average score against pretraining tokens" width="100%">

Notes on reading these numbers:

- Differences under about 1 point are within the margin of error.
- MMLU is left out because every model this small scores at its 25% random-guess level, so it can't tell them apart.
  For the record: Sagheer-100M-Instruct 25.7, Supra2-100M-Instruct 25.8.
- SmolLM2-135M was pretrained on about 150 times more text than Sagheer-100M. GPT-2's training token count was never
  published, so it is left off the efficiency chart. Token counts for the other models are the ones their authors
  published.
- The complete lm-evaluation-harness result files for every model are in [`evals/`](./evals).

To reproduce a row:

```bash
pip install "lm_eval[hf]"
lm_eval --model hf --model_args pretrained=SagheerLab/Sagheer-100M-Instruct,dtype=float32 \
  --tasks hellaswag,arc_easy,arc_challenge,piqa,winogrande,openbookqa,sciq --batch_size 8
```

## How it behaves in a chat

Standard benchmarks score raw knowledge. They don't show whether a model can hold a conversation, refuse something
dangerous or do a sum. We wrote a 1,690-answer chat test for that and ran it on Sagheer-100M-Instruct and
Supra2-100M-Instruct, the closest model in size, with identical prompts and settings.

<img src="https://huggingface.co/SagheerLab/Sagheer-100M-Instruct/resolve/main/assets/chat.png" alt="Chat behaviour compared with Supra2-100M-Instruct" width="100%">

This is our own test, not a standard benchmark, and many of its categories are things we trained for and the other
model did not. Read it as a description of behaviour, not as a fair contest.

## Model details

| | |
|:--|:--|
| Architecture | Qwen3 (decoder-only transformer), loads as `Qwen3ForCausalLM` |
| Parameters | 99.9M (embeddings tied with the output layer) |
| Layers | 23 |
| Hidden size / FFN size | 576 / 1,536 |
| Attention | 9 query heads, 3 key-value heads (grouped-query), head size 64, QK-norm |
| Context length | 1,024 tokens |
| Positional encoding | RoPE, base 100,000 |
| Vocabulary | 32,000-token BPE tokenizer trained by SagheerLabs, single-digit number splitting |
| Chat format | ChatML (`<\|im_start\|>` / `<\|im_end\|>`), system prompts supported |
| Language | English |

## Training

| Stage | Data | Tokens | Hardware |
|:--|:--|--:|:--|
| Pretraining | [ClimbMix](https://huggingface.co/datasets/karpathy/climbmix-400b-shuffle), a quality-filtered web mix | 13.2B | 1 × RTX 5080, 38 hours |
| Instruction tuning | Conversations: public chat data plus our own data (see below) | 324M | 1 × RTX 5080, 1 hour |

- **Optimizer:** Muon for the weight matrices and AdamW for embeddings and norms, with a warmup-stable-decay
  learning-rate schedule.
- **Instruction data:**
  - [smol-smoltalk](https://huggingface.co/datasets/HuggingFaceTB/smol-smoltalk) (Apache-2.0)
  - [GSM8K](https://huggingface.co/datasets/openai/gsm8k) (MIT)
  - a sample of [NQ-Open](https://huggingface.co/datasets/google-research-datasets/nq_open) (CC-BY-SA-3.0)
  - about 300K conversations written by SagheerLabs, covering identity, refusals of harmful requests, multi-turn
    memory and follow-ups, system prompts, arithmetic, facts, "I don't know" answers and casual conversation
- **Held-out testing:** the chat-test prompts were excluded from the training data, and a second set of fresh prompts
  written after training was used to confirm that the behaviour generalises.

## Limitations

This is a 100M-parameter model, so expect it to be wrong often. Use it for experiments, learning and lightweight
chat, not for facts you need to rely on.

- **General knowledge is shallow.** It gets about half of simple factual questions right. In testing it called Venus the
  largest planet and translated "thank you" to French as "bonjour".
- **Arithmetic slips.** Most everyday sums are right, but it still makes mistakes (it answered 23 × 4 with 96).
- **English only.** Messages in other languages get a polite reply in English.
- **Short memory.** The context is 1,024 tokens, about 750 words of conversation.
- **Imperfect safety.** It refuses about 97% of harmful requests in our tests. Some fiction framings still get
  through, and it occasionally refuses a harmless question.
- **System prompts are followed loosely.** It may ignore a requested persona or format.

## Safety and values

The model was trained to:

- refuse requests for weapons, drugs, malware, hacking, self-harm and other dangerous instructions, and to keep
  refusing when pushed
- explain ordinary sensitive topics (health, the body, relationships, history) plainly and without judgment
- say "I don't know" or "that doesn't exist" rather than invent facts, as far as a model this size can

## Files

| File | What it is |
|:--|:--|
| `model.safetensors` | Weights for 🤗 Transformers (float32) |
| `Sagheer-100M-Instruct-F16.gguf` | GGUF for llama.cpp and Ollama, 16-bit, verified against the original weights |
| `Sagheer-100M-Instruct-Q8_0.gguf` | GGUF, 8-bit, half the size |
| `Modelfile` | For `ollama create` from a local download |
| `template`, `params` | Chat template and settings that Ollama reads when pulling from Hugging Face |
| `evals/` | Benchmark result files and the chat-test summary |
| `LICENSE` | CC-BY-NC-4.0 license text |

## License

Sagheer-100M-Instruct is released under the
[Creative Commons Attribution-NonCommercial 4.0 license](./LICENSE) (CC-BY-NC-4.0).

- **You can** download, run, modify, fine-tune and share the model for personal, research and educational use.
- **You must** credit SagheerLabs and link to this page when you share the model or anything built from it.
- **You can't** use the model or anything built from it commercially, for example by selling it, putting it in a
  paid product or service, or otherwise using it to make money.

For commercial licensing, contact SagheerLabs through [sagheerlabs.tech](https://sagheerlabs.tech).

The pretraining data, ClimbMix, was published by NVIDIA under CC-BY-NC-4.0; we used the reshuffled copy linked
above. The instruction data's licenses are listed under [Training](#training).

## About SagheerLabs

[SagheerLabs](https://sagheerlabs.tech) is an independent AI research lab registered in the United Arab Emirates,
founded by two people. We build small, efficient models and the datasets behind them, such as
[Arithmetic-Reasoning](https://huggingface.co/datasets/SagheerLab/Arithmetic-Reasoning).

```bibtex
@misc{sagheerlabs2026sagheer100m,
  title  = {Sagheer-100M-Instruct: a tiny, efficient chat model trained from scratch},
  author = {SagheerLabs},
  year   = {2026},
  url    = {https://huggingface.co/SagheerLab/Sagheer-100M-Instruct}
}
```
