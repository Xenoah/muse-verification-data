---
license: apache-2.0
license_link: https://huggingface.co/Qwen/Qwen3-1.7B/blob/main/LICENSE
language:
- en
library_name: gguf
pipeline_tag: text-generation
base_model: BuilderHelm/Kanso-Koi-1.0
base_model_relation: quantized
quantized_by: BuilderHelm
metrics:
- wer
tags:
- Kanso
- ZenVoice
- gguf
- llama.cpp
- Qwen3
- Quantized
- On-Device
- Dictation
- Text Formatting
- Punctuation Restoration
- Inverse Text Normalization
- Disfluency Removal
---

# Kanso Koi 1.0 GGUF

<!-- builderhelm-header -->
<div align="center">
  <img src="assets/kanso-koi.png" width="160" alt="Kanso Koi"/>
</div>

<div align="center">
  <a href="https://getzenvoice.com"><img alt="ZenVoice: Homepage" src="https://img.shields.io/badge/ZenVoice-Homepage-536af5?labelColor=555"/></a>
  <a href="https://getzenvoice.com/download"><img alt="Download: ZenVoice for Mac" src="https://img.shields.io/badge/Download-ZenVoice%20for%20Mac-536af5?labelColor=555&logo=apple&logoColor=white"/></a>
  <br>
  <a href="https://huggingface.co/BuilderHelm"><img alt="Hugging Face: BuilderHelm" src="https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-BuilderHelm-ffc107?labelColor=555"/></a>
  <br>
  <a href="#license"><img alt="License: Apache 2.0" src="https://img.shields.io/badge/License-Apache%202.0-f5de53?labelColor=555"/></a>
  <img alt="Runs on: llama.cpp" src="https://img.shields.io/badge/Runs%20on-llama.cpp-8b8b8b?labelColor=555"/>
</div>
<!-- builderhelm-header -->

GGUF builds of [Kanso Koi 1.0](https://huggingface.co/BuilderHelm/Kanso-Koi-1.0), ZenVoice's
on-device dictation cleanup model, for [llama.cpp](https://github.com/ggml-org/llama.cpp) on
Windows, Linux and macOS.

## Model Description

Koi converts raw speech-to-text output into clean written text while preserving the speaker's
wording and meaning. It is a single-purpose formatter, not a chat model.

- **Punctuation and Capitalization:** Restores punctuation, casing and sentence boundaries.
- **Disfluency Removal:** Removes fillers and false restarts.
- **Self-Corrections:** Applies spoken corrections such as "monday sorry i meant tuesday".
- **Inverse Text Normalization:** Writes numbers, money, dates, times, URLs and email addresses
  in written form.
- **Protected Text:** Leaves names, file paths, code identifiers and flags unchanged.
- **App Context:** Adapts tone and casing to an optional `app:` line.

| Property | Value |
| --- | --- |
| Base Model | [Qwen3-1.7B](https://huggingface.co/Qwen/Qwen3-1.7B) with the Kanso Koi 1.0 LoRA adapter merged |
| Parameters | 1.7B |
| Language | English |
| Context Length | 32,768 tokens; 1,024 is sufficient for dictation |

### Examples

Q4_K_M outputs from the acceptance run:

| Input | Output |
| --- | --- |
| `well um please check the second paragraph` | Please check the second paragraph. |
| `the receipt totals eighteen dollars and sixty cents` | The receipt totals $18.60. |
| `send it on monday sorry i meant tuesday` | Send it on Tuesday. |
| `the draft is ready i will send it this afternoon please check the figures first` | The draft is ready. I will send it this afternoon. Please check the figures first. |
| `the path is /tmp/zenvoice-test/output.txt` | The path is /tmp/zenvoice-test/output.txt. |
| `app: Slack`<br>`hey team the draft is ready` | Hey team, the draft is ready. |

## Files

| File | Size | Notes |
| --- | --- | --- |
| [`Kanso-Koi-1.0-Q4_K_M.gguf`](https://huggingface.co/BuilderHelm/Kanso-Koi-1.0-GGUF/blob/main/Kanso-Koi-1.0-Q4_K_M.gguf) | 1.28&nbsp;GB | **Recommended.** Smallest and fastest; more accurate than the MLX release. |
| [`Kanso-Koi-1.0-Q5_K_M.gguf`](https://huggingface.co/BuilderHelm/Kanso-Koi-1.0-GGUF/blob/main/Kanso-Koi-1.0-Q5_K_M.gguf) | 1.47&nbsp;GB | Highest measured accuracy. |
| [`Kanso-Koi-1.0-Q6_K.gguf`](https://huggingface.co/BuilderHelm/Kanso-Koi-1.0-GGUF/blob/main/Kanso-Koi-1.0-Q6_K.gguf) | 1.67&nbsp;GB | No measured gain over Q5_K_M. |
| [`Kanso-Koi-1.0-Q8_0.gguf`](https://huggingface.co/BuilderHelm/Kanso-Koi-1.0-GGUF/blob/main/Kanso-Koi-1.0-Q8_0.gguf) | 2.17&nbsp;GB | Near-lossless reference. |
| [`Kanso-Koi-1.0-F16.gguf`](https://huggingface.co/BuilderHelm/Kanso-Koi-1.0-GGUF/blob/main/Kanso-Koi-1.0-F16.gguf) | 4.07&nbsp;GB | Unquantized source for custom quantization. |

<details>
<summary>SHA-256 checksums</summary>

```text
535dc4bfa2ece037a4ee3e777906aeca30627b721df8418137c314ca3d9f04ec  Kanso-Koi-1.0-Q4_K_M.gguf
52a48f2f593ad291039d7cf621e7b7d6f2b000fc4bbbc6f832963273c35f090f  Kanso-Koi-1.0-Q5_K_M.gguf
3f912df22eee04884eb9c253db33ba093564b6e58c557506c8005616301b8484  Kanso-Koi-1.0-Q6_K.gguf
37a093ab0c0de14eb65098c7421b21ec7c4b7785a57feb6bef2de671be9eecbc  Kanso-Koi-1.0-Q8_0.gguf
53b4549e8cbde22be00fabee967cfb1afe7f2d86c4d823c2fe7c7fe2869e7134  Kanso-Koi-1.0-F16.gguf
```

</details>

## Usage

### Quick Start

```bash
llama-server -hf BuilderHelm/Kanso-Koi-1.0-GGUF:Q4_K_M --jinja --reasoning off -c 1024
```

### Required Settings

| Setting | Value |
| --- | --- |
| Thinking&nbsp;Mode | Disabled (`--reasoning off`) |
| Sampling | Greedy (temperature 0), up to 200 new tokens |
| System&nbsp;Prompt | Exactly as below |
| Conversation | One dictation per request, no history |
| Input&nbsp;Text | Unicode NFC; skip empty or whitespace-only input |
| App&nbsp;Context | Optional first line, e.g. `app: Slack` |

Results were measured only with these settings. Koi generates invented text for empty input.

### System Prompt

```text
You clean up raw speech-to-text dictation. Fix punctuation and capitalization, remove filler words and false restarts, and restore the written forms of numbers, dates, times, money, URLs, and email addresses. Keep the speaker's meaning and wording. If an 'app:' line is given, match capitalization and tone to that context. Output only the cleaned text, with no commentary.
```

### Prompt Format

ChatML with an empty thinking block and no BOS token. llama.cpp's built-in template produces it
exactly with `--jinja --reasoning off`.

```text
<|im_start|>system
{system_prompt}<|im_end|>
<|im_start|>user
{dictation}<|im_end|>
<|im_start|>assistant
<think>

</think>

```

### Python

```python
import unicodedata
from openai import OpenAI

SYSTEM = ("You clean up raw speech-to-text dictation. Fix punctuation and capitalization, "
          "remove filler words and false restarts, and restore the written forms of numbers, "
          "dates, times, money, URLs, and email addresses. Keep the speaker's meaning and "
          "wording. If an 'app:' line is given, match capitalization and tone to that context. "
          "Output only the cleaned text, with no commentary.")

client = OpenAI(base_url="http://127.0.0.1:8080/v1", api_key="none")

def clean(dictation: str, app: str | None = None) -> str:
    text = unicodedata.normalize("NFC", dictation).strip()
    if not text:
        return ""
    if app:
        text = f"app: {app}\n{text}"
    reply = client.chat.completions.create(
        model="koi", temperature=0, max_tokens=200,
        messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}])
    return reply.choices[0].message.content.strip()

print(clean("the budget is two thousand five hundred dollars and fifty cents"))
# The budget is $2,500.50.
```

Other GGUF runtimes, such as LM Studio and Ollama, have not been tested.

## Evaluation

### Benchmark

`eval_v500`: 500 leakage-controlled dictations, greedy decoding, Apple M5. GGUF files ran on the
llama.cpp CPU backend. The MLX baseline is the 4-bit base with its live adapter.

| Model | WER ↓ | Exact Match ↑ | Punct F1 ↑ | Capitalization ↑ | New Content ↓ | Speed (tok/s) |
| --- | --- | --- | --- | --- | --- | --- |
| MLX Kanso Koi 1.0 | 5.50% | 65.8% | 0.863 | 98.9% | 2.0% | — |
| F16 | 4.93% | 67.8% | 0.873 | 98.8% | 2.0% | — |
| Q8_0 | 4.87% | 68.0% | 0.871 | 98.8% | 2.0% | 62 |
| Q6_K | 5.00% | 68.2% | 0.883 | 98.9% | 2.1% | 78 |
| Q5_K_M | **4.75%** | **69.6%** | **0.885** | **99.1%** | **1.5%** | 86 |
| **Q4_K_M** | 5.34% | 67.6% | 0.875 | 99.0% | 2.0% | **94** |

Speed is decode throughput on the Metal backend.

### Results by Category

Q4_K_M, with Q5_K_M in brackets:

| Category | Dictations | WER ↓ | Exact Match ↑ | Punct F1 ↑ |
| --- | --- | --- | --- | --- |
| Questions | 72 | 0.3% (0.3%) | 95.8% (95.8%) | 0.972 (0.972) |
| Heavy Fillers | 94 | 4.6% (2.7%) | 87.2% (90.4%) | 0.991 (0.997) |
| Fillers | 43 | 7.1% (7.2%) | 72.1% (72.1%) | 0.985 (0.985) |
| Fragments | 62 | 3.7% (3.7%) | 66.1% (69.4%) | 0.753 (0.796) |
| Numbers, Money, Dates | 105 | 9.2% (8.3%) | 61.0% (63.8%) | 0.980 (0.985) |
| Run-On Sentences | 64 | 7.3% (7.1%) | 48.4% (48.4%) | 0.865 (0.855) |
| Exclamations | 60 | 4.2% (4.2%) | 33.3% (36.7%) | 0.450 (0.483) |

### Acceptance Tests

Each file was run twice on a frozen 120-case regression suite and compared case by case with the
MLX release. All five files passed every criterion in both runs.

| Criterion | Pass Condition |
| --- | --- |
| Word Error Rate | Paired 95% CI upper bound ≤ +0.5 points |
| Exact Match | Paired 95% CI lower bound ≥ −2 points |
| Punctuation F1 | Change ≥ −0.01 |
| Manual Review | No dropped content, altered numbers or names, or reversed negation |

## Model Conversion

1. Merged the LoRA adapter (rank 32, scale 2.0) into the BF16 Qwen3-1.7B weights in FP32.
2. Converted to F16 GGUF with llama.cpp `29c720eaf72fcf8e4e61a56a88b994d92668261d`.
3. Quantized each file from the F16 source with `llama-quantize` defaults, without an importance
   matrix.
4. Verified tokenizer, chat template and metadata against the source, then ran the acceptance tests.

Training details are on the [MLX model card](https://huggingface.co/BuilderHelm/Kanso-Koi-1.0).

## Limitations

- **English Only:** Non-English dictation, such as Hindi or Arabic, is translated rather than
  formatted.
- **Exclamations:** Often rendered with a period instead of an exclamation mark.
- **Spoken Email Addresses:** Not always restored, e.g. "anna at example dot com" becomes
  "Anna at example.com".
- **Long Input:** Tested up to about 55 words; split longer dictations at sentence boundaries.
- **Platforms:** Validated on macOS arm64 only (Metal and CPU).
- **Out of Scope:** Chat, question answering, summarization and translation.

## License

Apache-2.0, following the [Qwen3-1.7B license](https://huggingface.co/Qwen/Qwen3-1.7B/blob/main/LICENSE).

## Citation

```bibtex
@misc{kanso_koi_1_0_gguf,
  title        = {Kanso Koi 1.0 GGUF},
  author       = {{BuilderHelm AI}},
  year         = {2026},
  howpublished = {https://huggingface.co/BuilderHelm/Kanso-Koi-1.0-GGUF}
}
```

Published by **BuilderHelm AI**.
