# 第31回 証跡メモ: OCRia-nano-1 主張検証 (2026-11-26)

## 検証対象の主張 (一次資料)
- 発表日: 公式ブログの Published 欄で 2026-11-23 を確認 (2026-11-26にページを直接取得して照合)
- ParseBench-2 内訳 (HFモデルカードの dimension 表): OCRia-nano-1 は Tables 59.5 (公式ブログ本文でも「59.2 overall, including 59.5 on tables」と明記)、LiteParse+Tesseract は Tables 36.2。Layout は 72.4 対 49.4
- ルーター: HFモデルカードに「picks a recognizer per line crop」と明記。公式ブログでは「ページの多数派スクリプトを選び、行ごとに上書きしうる」と説明
出典: LlamaIndex公式ブログ https://www.llamaindex.ai/blog/introducing-ocria-nano-1 / HFモデルカード https://huggingface.co/llamaindex/OCRia-nano-1 / 技術レポート https://www.llamaindex.ai/ocria/ocria-nano-1-report.pdf
1. 合計8.1Mパラメータの7モデル構成 (det 0.08 + router 0.04 + latin 0.80 + world 0.97〜0.98 + rtl 0.71 + cjk 1.27 + LayoutNet 4.27 = 8.14〜8.15M)
2. CPU 1コアで1ページ平均426ms (P90 862ms)、16 vCPUで27.8 pages/s、LiteParse+Tesseract比で約2倍高速 (Tesseract側は751ms/ページ、14.2 pages/s)
3. ParseBench-2 (LlamaIndex自社ベンチ) で59.2点、Indra 55.1、Marker 52.5、LiteParse+Tesseract 48.7 を上回る
4. 導入パッケージは Linux で59.9MB (ONNX Runtime込み60〜75MB)

## 先行研究・独立検証チェック
- carouter.ai (2026-11-24, GB10で7モデル実測): OCRia-nano-1 の olmOCR-Bench は60.1%でモデルカードの60.9と近接。OmniDocBenchでは50.22 (数式リーダーが無いため数式24.59)。→ olmOCR系には独立検証あり。ParseBench-2自体はLlamaIndex製で、第三者の再現は確認できず。
- その他はベンダー数値の紹介記事のみ (promptszone, sulat等)。独自性は「弱い共有vCPU・1コアでの自前実測と日本語ページでの比較」に限定する。

## 実測環境
- VM: AMD EPYC 9D25、共有約1.5 vCPU配分、メモリ約8GB。taskset -c 0 で1コアに固定、--num-workers 1
- LiteParse: lit 2.21.2 (pip venv)、モデル: ocria-nano@1.0.0 を `lit models pull` で取得
- テスト文書: 正解テキスト既知の自作ページを画像のみPDF化 (テキスト層なし、OCR必須)
  - page_en.pdf: 英語4行 / page_jp.pdf: 日本語3行 / page_table.pdf: 英語2行+3列4行の表 / page_en_x10.pdf: 英語ページ10ページ連結

## 実測結果 (生データ: bench-results.json, bench2-results.json)
### サイズ
- モデルパッケージ実測: 59.9MB (`lit models list` 表示) → 公称59.9MB (Linux) と一致
- ONNXファイル実バイト合計: 約30.4MB (det 340K, router 156K, rec_latin 922K, rec_world 3.8M, rec_rtl 2.8M, rec_cjk 4.9M, tablenet 17M)。残りはONNX Runtime等

### 速度 (内部total時間 = lit の stderr `total:` 行、プロセス起動含まず)
- 単一ページ (内部時間・中央値, 3回): 英語 OCRia 989.2ms / Tesseract 666.9ms、日本語 OCRia 987.9ms / Tesseract 479.8ms (ただしTesseract日本語出力は崩壊、下記)
- 10ページ連結 (内部時間/ページ, 2回): OCRia 504.6 / 527.7ms、Tesseract 585.1 / 617.5ms → OCRiaが約14〜17%高速。公称426msに対し本環境では+19〜24%
- 解釈: 単一ページではモデル読み込み等の固定費が支配的で、ページ数を増やして償却すると公称に近づく。ベンダーの「Tesseract比2倍」は16 vCPUスループットの数字 (27.8 vs 14.2 pages/s) であり、1コアレイテンシ比の公称は426 vs 751 = 1.76倍。本環境の1コア実測比は約1.16倍にとどまった
- 初回Tesseract実行では ocr 4749.3ms を記録した回もあり (コールド/混雑時)、共有VMのばらつきは大きい

### 精度 (正解テキストとの空白正規化後の文字差分)
- 英語ページ: OCRia / Tesseract とも正解と完全一致 (差分は lit が付ける "--- Page 1 ---" ヘッダのみ)。初期集計のCER 0.0643はこのヘッダ混入による見かけの値で、本文CERは0
- 日本語ページ: OCRia は正解と完全一致 (同上)。Tesseract既定 (ocr-language=eng) は "HB, TY," のみで全滅。--ocr-language jpn では大意は読めるが分かち書き状に断片化し、jpn_vert データ欠落エラーも出力、ocr 4059.9ms
- 表ページ (OCria): セル文字列は概ね再現されたが、1行目 (Apple) の Qty "3" が独立した値として復元されず (行は "Apple 300" となった)。他の行 (Banana 5 250、Total 550) は復元。表の構造復元は完璧ではない

### 検証できなかったもの
- ParseBench-2 59.2点そのもの: ベンチ・採点器は公開されているが、本VMの規模・時間では300ページ規模の再実行は未実施。未検証と明記する
- Marker / Indra との直接比較: 未実施 (自前データでの方向性確認は Tesseract 比較まで)
- 16 vCPUスループット 27.8 pages/s: 本VMは約1.5 vCPU配分のため検証不能

## ライセンス注意
- ウェイトは改変OpenRAIL-M系の OCRia-nano-1 Model License (研究・評価は無料、商用は年収・資金調達の条件あり)。LiteParse本体は Apache 2.0
