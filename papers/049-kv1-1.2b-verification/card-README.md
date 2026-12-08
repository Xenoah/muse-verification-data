---
license: other
license_name: lfm1.0
license_link: LICENSE
base_model: klein-ml/KV1-1.2B
base_model_relation: quantized
library_name: gguf
pipeline_tag: text-generation
tags:
- gguf
- llama-cpp
- lfm2
---

# KV1-1.2B-GGUF

[![Base model](https://img.shields.io/badge/base-klein--ml%2FKV1--1.2B-blue)](https://huggingface.co/klein-ml/KV1-1.2B)
[![License](https://img.shields.io/badge/license-LFM%20Open%201.0-blue)](./LICENSE)

GGUF conversions of [klein-ml/KV1-1.2B](https://huggingface.co/klein-ml/KV1-1.2B), derived from [LiquidAI/LFM2.5-1.2B-Instruct](https://huggingface.co/LiquidAI/LFM2.5-1.2B-Instruct) with KV-cache quantization-aware training for a 2-bit cache.

Stock llama.cpp does not implement the checkpoint's 2-bit KV cache. It runs the weights using its own supported cache types. For the runtime that implements the model's cache, see [klein-ml's model card](https://huggingface.co/klein-ml/KV1-1.2B).

## Files

| File | Size |
|---|---:|
| [KV1-1.2B-BF16.gguf](./KV1-1.2B-BF16.gguf) | 2.34 GB |
| [KV1-1.2B-Q2_K.gguf](./KV1-1.2B-Q2_K.gguf) | 0.48 GB |
| [KV1-1.2B-Q3_K_M.gguf](./KV1-1.2B-Q3_K_M.gguf) | 0.60 GB |
| [KV1-1.2B-IQ4_XS.gguf](./KV1-1.2B-IQ4_XS.gguf) | 0.66 GB |
| [KV1-1.2B-Q4_K_S.gguf](./KV1-1.2B-Q4_K_S.gguf) | 0.70 GB |
| [KV1-1.2B-Q4_K_M.gguf](./KV1-1.2B-Q4_K_M.gguf) | 0.73 GB |
| [KV1-1.2B-Q5_K_M.gguf](./KV1-1.2B-Q5_K_M.gguf) | 0.84 GB |
| [KV1-1.2B-Q6_K.gguf](./KV1-1.2B-Q6_K.gguf) | 0.96 GB |
| [KV1-1.2B-Q8_0.gguf](./KV1-1.2B-Q8_0.gguf) | 1.25 GB |
| [imatrix.gguf](./imatrix.gguf) | 2.34 MB |

The quantized files use [imatrix.gguf](./imatrix.gguf). BF16 is the unquantized conversion.

## How to run

Requires a llama.cpp build with LFM2 support.

```sh
llama-cli -m KV1-1.2B-Q4_K_M.gguf -st -p "Explain how a heat pump works." -n 128
```

## Accuracy

Mean KL divergence and top-1 agreement are measured against the BF16 GGUF on 512-token chunks of WikiText-2, chat text and held-out text; charts use WikiText-2 ([data](./accuracy-by-size.csv)).

| Quant | Size | WikiText-2 KL | top-1 | Chat KL | top-1 | Held-out KL | top-1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Xylolabs BF16** | 2.343 GB | 0.000045 | 99.598% | 0.000032 | 99.725% | 0.000038 | 99.745% |
| **Xylolabs Q2_K** | 0.483 GB | 0.489100 | 65.603% | 0.364506 | 73.882% | 0.530517 | 65.275% |
| **Xylolabs Q3_K_M** | 0.600 GB | 0.121888 | 81.426% | 0.081154 | 87.588% | 0.118618 | 83.118% |
| **Xylolabs IQ4_XS** | 0.663 GB | 0.047491 | 88.235% | 0.033110 | 91.608% | 0.047569 | 88.451% |
| **Xylolabs Q4_K_S** | 0.700 GB | 0.035893 | 89.833% | 0.024449 | 92.559% | 0.034045 | 90.686% |
| **Xylolabs Q4_K_M** | 0.731 GB | 0.032203 | 90.147% | 0.022258 | 93.127% | 0.030316 | 91.176% |
| **Xylolabs Q5_K_M** | 0.843 GB | 0.009376 | 94.716% | 0.006321 | 96.275% | 0.009376 | 94.853% |
| **Xylolabs Q6_K** | 0.963 GB | 0.004100 | 96.446% | 0.002398 | 97.892% | 0.003592 | 96.902% |
| **Xylolabs Q8_0** | 1.246 GB | 0.000844 | 98.402% | 0.000539 | 99.039% | 0.000835 | 98.333% |

All files and rivals: [BENCHMARKS.md](./BENCHMARKS.md)

![WikiText-2 mean KL divergence by file size](./accuracy-mean-kl-dark.png)

![WikiText-2 top-1 accuracy by file size](./accuracy-top1-dark.png)

## Which file for your hardware

| Hardware | Memory | File | Context |
|---|---|---|---:|
| RTX 4090 / RTX 3090 | 24 GB | `KV1-1.2B-BF16.gguf` (2.34 GB) | 32K |
| RTX 5090 | 32 GB | `KV1-1.2B-BF16.gguf` (2.34 GB) | 32K |
| RTX 6000 Ada, or 2 x 24 GB | 48 GB | `KV1-1.2B-BF16.gguf` (2.34 GB) | 32K |
| One H100 | 80 GB | `KV1-1.2B-BF16.gguf` (2.34 GB) | 32K |
| RTX PRO 6000 Blackwell (GDDR7) | 96 GB | `KV1-1.2B-BF16.gguf` (2.34 GB) | 32K |
| DGX Spark | 128 GB unified | `KV1-1.2B-BF16.gguf` (2.34 GB) | 32K |
| Mac Studio M5 Max | 128 GB unified | `KV1-1.2B-BF16.gguf` (2.34 GB) | 32K |
| One H200 (HBM3e) | 141 GB | `KV1-1.2B-BF16.gguf` (2.34 GB) | 32K |
| One B200 | 192 GB | `KV1-1.2B-BF16.gguf` (2.34 GB) | 32K |
| Mac Studio M5 Ultra | 256 GB unified | `KV1-1.2B-BF16.gguf` (2.34 GB) | 32K |
| Mac Studio M5 Ultra | 512 GB unified | `KV1-1.2B-BF16.gguf` (2.34 GB) | 32K |
| One B300 (HBM3e) | 288 GB | `KV1-1.2B-BF16.gguf` (2.34 GB) | 32K |

## License

[LFM Open License v1.0](./LICENSE) (Licensor: Liquid AI, Inc.; commercial use requires annual revenue under $10M). Derived from LiquidAI/LFM2.5-1.2B-Instruct via klein-ml/KV1-1.2B; Xylolabs converted the weights to GGUF and quantized non-BF16 files with its own importance matrix. Full details in [NOTICE](./NOTICE).

## Updates

- 2026-12-05: Moved the full comparison to BENCHMARKS.md.
- 2026-12-03: First release: GGUF quants with our importance matrix.

