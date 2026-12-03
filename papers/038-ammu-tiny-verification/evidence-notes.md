# 第38回 証跡メモ: Ammu-1.0 FactCheck-Need Tiny ONNX INT8 の主張検証

実施日: 2026-11-30（JST）。環境: 共有vCPUクラウドVM（AMD EPYC 9D25、表示4 vCPU、メモリ約7.9GB）、ONNX Runtime 1.32.0、transformers 5.24.1（トークナイザのみ、PyTorchなし）、scikit-learn 1.9.1。

## 一次資料
- ベンダー公式ブログ（Hugging Face、2026-11-06公開）「Benchmarking Quantized Ammu-1.0 Fact-Check Need Classification Models: Fast INT8 on CPU (Part 1)」— 主要主張の出典。CPU機種・スレッド数・計測条件は本文のどこにも明記されていない（「standard CPU」のみ）。
- 公式モデルリポジトリ kalyan-ks/Ammu-1.0-FactCheck-Need-tiny-ONNX-INT8（commit 09ed0610579687449ab284c46488e9a5822156ae）
- 公式データセット kalyan-ks/fact-check-need-classification（commit 547f6cc3ec239e5146aa9ef9120c10e5ca6a6f3c）test.csv

## 主張（Tiny INT8、Selected = Dynamic INT8 + Sensitive Layers FP32）
- サイズ 90.3 MB（FP32 122.4 MBから26.2%削減）
- 全体 Macro-F1 95.44%（Easy 98.79 / Medium 95.79 / Hard 93.47）、FP32 96.23%の99.18%を保持
- P50レイテンシ 9.41 ms、スループット 89.4 q/s（単一クエリ、CPU）
- パラメータ 32M、テストセット 4,214件（FACT 2,107 / NO_FACT 2,107、Easy 826 / Medium 1,688 / Hard 1,700）

## ファイル照合（hf-api-meta.json、実ダウンロード）
- model_quantized.onnx 実バイト数 94,661,332 = 90.28 MiB（公称90.3はMiB換算で一致。10進MBでは94.66）。SHA256 3969a2f60890120a97fbe5fcd8c78cc06ca43018f3dff1a777e95aa8fd76448a
- FP32版 model.safetensors 128,133,624バイト = 122.20 MiB（公称122.4とほぼ一致、MiB前提）
- Base INT8 298,479,770バイト = 284.65 MiB（公称284.7とMiBで一致）
- 削減率（実バイト）: 1 - 94,661,332/128,133,624 = 26.12%（公称26.2%と一致）

## ONNXグラフ照合（onnx-graph.json）
- 初期化子要素総数 32,031,820 ≒ 32M（公称一致）
- 内訳: FP32要素 20,750,631（64.8%）、INT8要素 11,281,189（35.2%）。埋め込み 50,368×384=19,341,312要素がFP32のまま（全体の60.4%）で、これが「INT8化しても90MB台にしかならない」主因
- MatMulInteger 37個 + DynamicQuantizeLinear 37個（動的INT8の実在を確認）、通常MatMul 27個（FP32維持層・ヘッド側）
- 初期化子バイト推定 94,283,713（実ファイルの99.6%）

## データセット照合
- test.csv 4,214件、ラベル 2,107/2,107、難度 Easy 826 / Medium 1,688 / Hard 1,700 — ブログ記載と完全一致

## 実測（bench-results.json、bench038.py、バッチ32で全件推論・最大長128・打ち切りあり）
- 全体 Macro-F1 95.37%（公称95.44、差 -0.07pt）、Accuracy 95.37%
- 難度別: Easy 98.79（公称98.79と完全一致）/ Medium 95.56（公称95.79、-0.23）/ Hard 93.53（公称93.47、+0.06）
- 混同行列: NO_FACT 正解2,017・誤90、FACT 正解2,002・誤105（全件評価の壁時計 103.82秒）
- ブログ例文5件はすべてブログ記載どおりの予測
- レイテンシ（先頭200件、単一クエリ、ウォームアップ20件）: 1スレッド P50 7.70ms / P95 15.83 / 平均8.57ms / 逐次116.7 q/s。4スレッド P50 7.01ms だが P95 72.95ms・平均19.78ms・逐次50.6 q/s（共有CPUの競合で悪化）
- ピークRSS 600.5MB（Python+ORT+トークナイザ+バッチ評価込みのプロセス全体）

## 日本語プローブ（ja-probe.json、定性・n=6・ベンチマークではない）
- 事実質問3件（首都、ノーベル賞、人口）はすべて FACT_CHECK_NEEDED で正
- 創作2件（就寝前のお話、俳句）は NO_FACT_CHECK_NEEDED で正（お話は確率0.5917と低め）
- 固有名詞抽出（日本語文）は NO_FACT_CHECK_NEEDED 想定に反し FACT_CHECK_NEEDED（確率0.9992）と誤分類。英語版の同種タスクはブログ例文・本実測とも NO_FACT_CHECK_NEEDED で正解。ブログ自身が「英語中心」と限界を明記している範囲の実例

## 先行研究チェック
- 検索範囲では第三者による独立再現は確認できず（ベンダーブログPart 1/Part 2とモデルカードのみ）。モデルカード間の数値には軽微な不整合あり（例: smallのカードはTiny FP32を96.35と記載、ブログは96.23）。本稿の独自性は「著者以外の環境での全テスト再現」「弱い共有CPUでの速度実測」「グラフ構造の照合」「日本語プローブ」にある

## 未検証
- Base版（150M）のF1・速度（ファイルサイズのみ照合）
- FP32版Tinyの実測F1（保持率99.18%はブログ内数値同士の比としてのみ確認）
- Vela-1.0 307Mベースライン 69.42%との比較（対象モデルの実測なし）
- 「検索を省いて2〜5秒節約」等の応用効果（主張の前提条件が環境依存で未測定）
- スループット89.4 q/sの計測条件（バッチ有無・スレッド数）がブログに無く、逐次単一クエリ換算でのみ比較した
