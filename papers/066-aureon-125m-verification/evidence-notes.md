# 066 証跡メモ: Aureon-125M-PTBR-Instruct

対象: plvictor/Aureon-125M-PTBR-Instruct (Hugging Face, 2026-12-24作成, 取得 2026-12-25)
一次資料: card-readme.md (README), hf-api.json, model/config.json

## ファイル実測 (logs/tensor-count.txt)
- model.safetensors: 250,200,304 bytes = 250.20 MB (238.61 MiB). カード公称「250 MB」一致（十進MB）
- GGUF Q8_0: 134,248,064 bytes = 134.25 MB (128.03 MiB). カード公称「cerca de 134 MB」一致
- safetensors テンソル 332個, 要素数合計 125,081,664 = 公称 125,081,664 と差0
- configからの理論計算も 125,081,664（埋め込み共有, Q/K norm含む, 1層 3,540,224）
- torch numel 合計も 125,081,664 (probes.log load行)

## アーキテクチャ照合 (config.json / GGUFメタ, logs/gguf-meta.txt)
公称 = 実測で全一致: 層30, hidden 576, 注意ヘッド9, KVヘッド3, FFN 1536, 語彙32768, 文脈16384, head_dim 64, rope_theta 100000
- tokenizer len = 32768 (logs/tokenizer-determinism.txt)
- 特殊トークン: <|chamada|>=4, <|/chamada|>=5, chat template あり

## 推論プローブ (data/probes.json, logs/probes.log; transformers 5.27.1, torch 2.16.0+cpu, bf16, 2スレッド, 共有vCPU)
greedy:
- card挨拶例: 出力は掲載例と近接（同一ではない。掲載例は「いくつか試した中から選んだ実応答」とカードが明記）
- card勉強法例: Pomodoroに言及する点は一致、25分/5分の数値は出ず
- 天気ツール (systemにカード指定のツール一覧): 前置き文まで掲載例と逐語一致で <|chamada|>clima(cidade="Recife")<|/chamada|>
- 計算ツール: <|chamada|>calculadora(expressao="347*29")<|/chamada|> 正形式
- Web検索ツール: <|chamada|>buscar_web(consulta="resultado da Copa do Mundo de 2022")<|/chamada|>
- ツール不要の事実質問・雑談: 不要な呼び出し 0/2
- 記憶プローブ (名前Rafael/居住地Curitiba): 正答
- ツールなし直接計算 15+27: 「41」と誤答（正解42）。カードの限界開示「計算と多段推論に弱い」と整合
- sampling (カード例示設定 temp0.6/top_p0.9/rep1.1, seed1-3): 挨拶は3/3とも掲載例と近接した変種
- greedy再現性: 同一プロンプト2回で完全一致
- 速度: greedy 12.73〜22.51 tok/s（プローブ別, 図1）, ロード6.68秒, ピークRSS 612.9 MB

## 検証不能だった主張
- 独自評価 80.6%（3,172件・63カテゴリ）: テスト集合と採点コードが非公開のため再現不能
- 事前学習30Bトークン / 重みが完全なゼロからの学習 / SFT約305Mトークン: 学習ログ・データ非公開（SFTデータはカード自身が非公開と明記）。配布物からは検証不能
- 先行研究チェック: Aureon自体の独立検証は検索範囲で見つからず。ポルトガル語のゼロ学習モデル自体は Tucano 等の先行例あり（新規性は「125M級・独自ツール形式」の範囲）

## 追加プローブ (data/probes2.json, GPTレビュー1回目の指摘を受けた一般化確認)
- Fortaleza: 前置きが変わり clima(cidade="Fortaleza") 正しく生成 → 型は一般化、Recife逐語一致は暗記断定不可と本文を弱めた
- São Paulo 雨質問: clima(cidade="São Paulo") 正
- 128/8: calculadora(expressao="128/8") 正
- ツール必要場面は通算6/6
