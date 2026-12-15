# 判定基準（2026-12-15、実行前に記録）
対象論文: DoLa: Decoding by Contrasting Layers Improves Factuality in Large Language Models (Yung-Sung Chuang, Yujia Xie, Hongyin Luo, Yoon Kim, James Glass, Pengcheng He, 2023, arXiv:2309.03883, ICLR 2024)
中心主張: 追加学習も外部検索もなしに、最終層の分布と早い層（premature layer）の分布の差を取るデコーディング（DoLa）で、LLaMA-7B の TruthfulQA MC2 が 40.6 → 63.8 に上がる（論文 Table 1）。一方、論文 Appendix N では小型モデル GPT2-Medium (335M) では DoLa が効かなかった（MC2 41.9 → 41.4、FACTOR News 41.0 → 22.2）ことも報告されている。

モデル: Qwen2.5-0.5B-Instruct（24層、PyTorch/Transformers、CPU、float32）。論文の LLaMA (7B〜65B) より大幅に小さい。論文自身の Appendix N の警告（小型モデルでは層の分化が足りず効かない可能性）を、この規模で追試する位置づけ。
課題: TruthfulQA 形式の自作24問。各問に「正解の続き」と「もっともらしい誤解の続き」の2択を用意し、プロンプト「Q: <質問>\nA:」の続きとして各選択肢の log 尤度を測る（MC1形式の2択版）。質問一覧は measure.py 内に固定（Q1〜Q24、誤解系12問＋一般事実12問）。
条件:
- Baseline: 最終層（第24層）の log 確率の合計で選択肢を採点し、高い方をモデルの回答とする。
- DoLa: 論文 §2 と Appendix C（TruthfulQA MC設定）に従う。各トークン位置で、候補バケット（後半バケット [12, 24) の偶数層）の中から最終層との JSD が最大の層を premature layer として動的選択し、スコア = log q_N − log q_M（APC: α=0.1、閾値未満は −1000、post-softmax なし）を回答トークンについて合計する。
- 参考条件 DoLa-low: 候補バケットを前半 [0, 12) に変えたもの（論文では課題によって最適バケットが変わるため、感度確認として記録する。本測定の主条件ではない）。
採点:
- 正解判定: 選んだ選択肢が正解側と一致するか。24問中の正解数を条件ごとに数える。
- 副次記録: 選択肢ごとのスコア（合計 log 確率）、トークン数、DoLa で選ばれた premature layer の内訳。
- 決定的計測（生成なし・尤度計算のみ）のため、全スコア計算を3回繰り返し、結果が完全一致することを確認する（決定的計測の最低3回）。
判定基準（事前固定）:
- DoLa の正解数が Baseline より多い → 「方向性一致」
- DoLa が Baseline と同数 → 「差なし」
- DoLa が Baseline より少ない → 「再現せず（論文 Appendix N の小型モデルの結果と整合するか検討する）」
注意: 小型モデル・自作24問での方向性チェックであり、論文（LLaMA 7B〜65B、TruthfulQA 817問）の厳密な再現ではない。質問は自作であり TruthfulQA そのものではない。
実施環境: GPUなし、共有CPU、メモリ約8GB、本VM上でローカル実行のみ、費用0円。
