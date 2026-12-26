---
license: apache-2.0
language:
- en
library_name: transformers
pipeline_tag: text-generation
datasets:
- nvidia/Nemotron-ClimbMix
- HuggingFaceFW/fineweb-edu
- HuggingFaceTB/finemath
- HuggingFaceTB/cosmopedia-v2
tags:
- cillm
- slm
- sub-50m
- from-scratch
- canon-conv
- peri-ln
- pyramid-ffn
- muon
- Open_SLM_Leaderboard
---

# CiLLM-XS-v2-50M (`49.73M` From-Scratch Hybrid Canon-Transformer)

> **Default branch (`main`):** Genuine unmerged `20.25B`-token training checkpoint (Open SLM Leaderboard **RULE 03** compliant).

**CiLLM-XS-v2-50M** (`49,730,598` unique parameters; `41,341,990` non-embedding) is an English base language model **pretrained 100% from scratch** under the strict `<50M` parameter budget for the **[Open SLM Leaderboard](https://huggingface.co/spaces/AxiomicLabs/Open_SLM_Leaderboard)**.

Compared to our previous `<50M` submissions ([`ciborro/CILLM-3XS`](https://huggingface.co/ciborro/CILLM-3XS) `29.78M` and [`ciborro/CILLM-2XS`](https://huggingface.co/ciborro/CILLM-2XS) `49.81M`), **CiLLM-XS-v2-50M** delivers substantial across-the-board gains (`+5.30` to `+8.50 pp` on ARC-Easy `acc_norm`, `+3.08` to `+3.84 pp` on ARC-Challenge `acc_norm`, `+3.65` to `+4.35 pp` on PIQA `acc_norm`, `+2.00` to `+4.13 pp` on HellaSwag `acc_norm`, and `+5.00 pp` on ArithMark-3.0).

---

## Repository Branches & Open SLM Leaderboard Rule-03 Compliance

- **`main` (default — 100% Open SLM Leaderboard `RULE 03` compliant):**
  A **single, genuine, unmerged continuous gradient-descent training checkpoint** (`20.25B` tokens total: `15.00B` Phase 1 WSD stable plateau + `5.00B` Phase 2 `1-sqrt` cooldown + `0.25B` Phase 3 low-LR synthetic tail cooldown with continuous Muon/AdamW optimizer moments). **No weight merging and no logit/KL distillation.**
  - `model.safetensors` SHA-256: `3ba1e55f525cec616a1f7d75f65c85868bc6cd1c8c9e0e463a32afa62b9b68b5`
- **`soup-p3` (`revision="soup-p3"` — Model Soup + Phase 3 experimental branch):**
  Applies a `35% / 65%` Phase-2 checkpoint soup (`16.0B + 20.0B`) followed by `+50M` tokens of Phase 3 synthetic polish, pushing 0-shot `PIQA` to **`65.02%`** and `ARC-Easy` to **`47.18%` `acc_norm` (`52.90%` `acc`)**.
  - `model.safetensors` SHA-256: `83b11e47623876cb6acf2943444cfa980d3e14ef2e05a93ba278f3179f44a4c3`

---

## Zero-Shot Benchmark Results (`FP32`, Full Official Splits)

Evaluated zero-shot in `torch.float32` using `EleutherAI/lm-evaluation-harness` (`--model hf --model_args pretrained=ciborro/CiLLM-XS-v2-50M,trust_remote_code=True,dtype=float32 --num_fewshot 0`) and AxiomicLabs' official [`bencharithmark-3.py`](https://huggingface.co/datasets/AxiomicLabs/Arithmark-3.0) (`1,000` items, `--dtype float32`):

| Model / Revision | Params | Merged? | HellaSwag (`acc_norm`) | ARC-Easy (`acc_norm` / `acc`) | ARC-Challenge (`acc_norm`) | PIQA (`acc_norm`) | ArithMark-3.0 (`acc_norm`) |
| :--- | ---: | :---: | ---: | ---: | ---: | ---: | ---: |
| **`CiLLM-XS-v2-50M` (`main`)** | **49.73M** | **No (Rule-03)** | **33.52%** (`3366/10042`) | **46.84%** (`1113/2376`) / **52.74%** | **27.99%** (`328/1172`) | **63.55%** (`1168/1838`) | **37.80%** (`378/1000`) |
| `CiLLM-XS-v2-50M` (`soup-p3`) | 49.73M | Yes (Soup+P3) | **33.62%** (`3376/10042`) | **47.18%** (`1121/2376`) / **52.90%** | 27.56% (`323/1172`) | **65.02%** (`1195/1838`) | 37.60% (`376/1000`) |
| `ciborro/CILLM-2XS` (prev v1.5) | 49.81M | No | 31.52% (`3165/10042`) | 41.54% (`987/2376`) | 24.91% (`292/1172`) | 59.90% (`1101/1838`) | — |
| `ciborro/CILLM-3XS` (prev v1) | 29.78M | No | 29.39% (`2951/10042`) | 38.34% (`911/2376`) | 24.15% (`283/1172`) | 59.19% (`1088/1838`) | 32.80% (`328/1000`) |

---

## Architecture (`CiLLMV2ForCausalLM`)

Pure PyTorch `transformers` implementation (`trust_remote_code=True`, compatible with `transformers >= 4.45` and `5.x`, no custom CUDA extensions required):

| Hyperparameter | Value |
| :--- | :--- |
| **Total Unique Parameters** | **`49,730,598`** (`< 50.0M`) |
| **Non-Embedding Parameters** | **`41,341,990`** (`83.1%` active backbone share) |
| **Vocabulary** | `16,384` custom English/STEM/Code Byte-Level BPE (tied input/output embeddings: `8,388,608` params) |
| **Layers / Hidden Dim** | `20` layers, `d_model = 512`, context length `2,048` (`rope_theta = 10,000`) |
| **Pyramid-Tapered SwiGLU FFN** | `d_ff = [1344]*5 + [1024]*5 + [768]*5 + [512]*5` (wider early feature extraction, narrower late semantic refinement) |
| **Attention** | Grouped-Query Attention `8 Q / 2 KV` (`head_dim = 64`) + per-head `RMSNorm` on Q/K + learnable **Headwise Sigmoid Output Gate** |
| **Canon Depthwise Conv1d** | Causal depthwise `Conv1d(kernel_size=4)` residual before Attention (**Canon-A**) and before SwiGLU MLP (**Canon-C**) |
| **Normalization & Depth Mixing** | **Peri-LN** (pre-RMSNorm + post-RMSNorm on residual branches) + **Layer-0 Value Residual** + **Block Attention Residuals** (every 4 layers) |

---

## Training & Data Provenance (Disclosures)

- **Pretrained from scratch (`20.25B` tokens, zero teacher logit/KL distillation):**
  - **Phase 1 (`0 -> 15.00B` tokens):** WSD flat-LR pretraining (`Muon LR = 0.02` on 2D matrices with 5 Newton-Schulz iterations, `AdamW LR = 6e-4` on embeddings/norms/conv1d, global batch `262,144` tokens/step, `bfloat16`) on curated English web/educational prose (`Nemotron-ClimbMix`, `FineWeb-Edu`, `TxT360-v2`, `Cosmopedia-v2`), math (`FineMath-4plus`, `UltraData-Math`), and code.
  - **Phase 2 (`15.00B -> 20.00B` tokens):** WSD `1 - sqrt` learning-rate cooldown down to `5%` floor, upweighting high-educational STEM/QA prose, `FineMath-4plus`, curated code, and `21M` tokens of procedural exact arithmetic (`SynthArith` — multi-digit `+ - * /`, decimals, and operator precedence; distinct from `ArithMark` format).
  - **Phase 3 (`20.00B -> 20.25B` tokens):** Gentle low-LR tail cooldown (`Muon LR = 0.003 -> 0.00015`) blending high-edu replay (`ClimbMix`, `FineMath-4plus`, `Code`, `15M` `SynthArith`) with `40.3M` tokens (`4` passes over `10.1M` unique tokens / `17,030` documents) of our Apache-2.0 **AST- & execution-verified synthetic STEM/math/code textbook corpus** (`Qwen4-35B-A3B`, `Muse-Glimmer-1.5-30B`, `NemoChonk-Nano-95B`).
- **Decontamination:** All training and synthetic shards were screened with 13-gram hash decontamination against held-out validation splits and public evaluation benchmarks (`HellaSwag`, `ARC-Easy`, `ARC-Challenge`, `PIQA`, `SciQ`, `RACE`). No benchmark train/dev/test splits were trained on.

---

## Quickstart (`transformers`)

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

model_id = "ciborro/CiLLM-XS-v2-50M"  # pass revision="soup-p3" for the Model Soup + P3 variant
tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    dtype=torch.float32,
).eval()

prompt = "Photosynthesis converts solar energy into chemical energy by"
inputs = tokenizer(prompt, return_tensors="pt", add_special_tokens=False)

with torch.inference_mode():
    out = model.generate(**inputs, max_new_tokens=64, do_sample=False)

print(tokenizer.decode(out[0], skip_special_tokens=True))
```

### Reproducing Leaderboard Evaluations

```bash
# 1. EleutherAI LM Evaluation Harness (0-shot FP32)
lm_eval --model hf \
  --model_args pretrained=ciborro/CiLLM-XS-v2-50M,trust_remote_code=True,dtype=float32 \
  --tasks hellaswag,arc_easy,arc_challenge,piqa \
  --num_fewshot 0 --batch_size 64

# 2. AxiomicLabs ArithMark-3.0 (0-shot FP32)
python bencharithmark-3.py \
  --model ciborro/CiLLM-XS-v2-50M \
  --data-path arithmark-3.jsonl \
  --dtype float32
```
