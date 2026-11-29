# 机上検証 — Chain of Draft (arXiv:2502.18600v2) 2026-11-29
- 要旨「7.6%」: Sports理解×Claude 3.5 Sonnet の CoD 14.3 / CoT 189.4 = 7.55% → 7.6%と一致（最小ケースの値であり全課題の平均ではない点に注意）
- Table 1 GSM8K GPT-4o: 43.9/205.1=21.4%（削減78.6%）。本文「80%削減」は概数として妥当。遅延 4.2→1.0秒 = 76.2%削減で本文と一致
- Table 1 GSM8K Claude: 39.8/190.0=20.9%（削減79.1%）。遅延 3.1→1.6秒 = 48.4%削減で本文と一致
- Table 3 Sports Claude: (1-14.3/189.4)=92.4%削減で本文と一致
- Table 4 Coin flip: GPT-4o (1-16.8/52.4)=67.9%→本文68%と一致。Claude (1-18.9/135.3)=86.0%→本文86%と一致
- Table 5 zero-shot Claude: CoD 65.5 - Standard 61.9 = +3.6ポイントで本文「only 3.6%」と一致
- Table 6 小型モデル: 全4モデルで CoD は Standard 超え・CoT 未満（Qwen1.5B 24.2 vs CoT 32.5、Qwen3B 43.1 vs 59.1、Llama3.2-3B 52.5 vs 70.7、Zoom 50.9 vs 77.7）。本文の「小型では差が開く」と整合
- 精度面の注意: GSM8K few-shot では CoD は CoT に GPT-4o -4.3pt / Claude -4.4pt と明確に負けており、要旨の「matches or surpasses」は課題依存（Date/Sports/Coinでは同等以上、GSM8Kとzero-shotでは劣る）
