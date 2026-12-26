# 067 証跡メモ: CiLLM-XS-v2-50M

対象: ciborro/CiLLM-XS-v2-50M (Hugging Face, 作成 2026-12-25T18:34:17Z, 取得 2026-12-26)
一次資料: card-readme.md (モデルカード), hf-api.json (sha e52a78fedb585cd2eca0183511bf11d39c77cda4), model/config.json

## ファイル実測 (logs/sha256.txt, logs/tensor-count.txt)
- model.safetensors: 198,959,000 bytes, 全テンソルFP32
- SHA-256 実測 3ba1e55f525cec616a1f7d75f65c85868bc6cd1c8c9e0e463a32afa62b9b68b5 = カード記載値と完全一致
- テンソル要素数合計 49,730,598 = カード公称 49,730,598 と差0
- 埋め込み core.tok_emb.weight [16384,512] = 8,388,608。49,730,598 - 8,388,608 = 41,341,990 = カード公称の非埋め込み数と差0（出力層は埋め込みと共有 tie のため二重計上なし）
- torch ロード時の numel 合計も 49,730,598 (test_load)

## アーキテクチャ照合 (config.json / カード表)
全一致: 層20, d_model 512, Qヘッド8, KVヘッド2, head_dim 64, 語彙16384, 文脈2048, rope_theta 10000, FFN段 [1344]*5+[1024]*5+[768]*5+[512]*5, Canon kernel 4, tie_word_embeddings true
- tokenizer len = 16384

## カード内分数の内部整合 (再計算)
- HellaSwag 3366/10042 = 33.52%, ARC-Easy acc_norm 1113/2376 = 46.84%, ARC-Challenge 328/1172 = 27.99%, PIQA 1168/1838 = 63.55%, ArithMark 378/1000 = 37.80% — 全てカードのパーセント表示と一致
- ARC-Easy acc 52.74% は 1253/2376 = 52.736% と整合

## 先行研究チェック
- CiLLM-XS-v2 自体の独立検証は検索範囲で見つからず（NeyroLearn のニュース記事はカードの要約転載で独立測定なし）
- Canon 層そのものは Physics of Language Models Part 4.1/4.2 (Allen-Zhu) が先行研究。本モデルの独自性は「50M未満・Canon採用の from-scratch 実装と公開ベンチマーク分数」という範囲に限られる
- 前任モデル CILLM-2XS / 3XS の著者スコアは Open SLM Leaderboard 提出討論に記録あり（著者測定でありリーダーボード検証ではない旨が 2XS カードに明記）

## ベンチマーク再現
- ArithMark-3.0: 公式 bencharithmark-3.py, FP32, CPU, batch 32, 評価 704.50秒 (logs/arithmark.log, data/arithmark-results/)
  - acc_norm 37.80% = カード公称 37.80% (378/1000) と完全一致。acc (raw) は 37.50% (375/1000)
  - カテゴリ別: time 100.00% (55件), geometry_perimeter 66.67%, geometry_area acc_norm 67.31%, multiplication 59.46% が高く、comparison 15.91% (44件), two_step_subtraction 15.62% はランダム (25%) 未満
- ARC/PIQA/HellaSwag: lm_eval 0.4.13 のデータセット取得が本環境の httpx2 経路で失敗 (RemoteProtocolError) のため、公式 parquet / PIQA公式配布 (yonatanbisk.com) を curl で取得し、lm_eval 0.4.13 の multiple_choice 方式を自作スクリプトで再現 (scripts/score_mc.py: 文脈と継続を別々に符号化、継続は " "+選択肢、acc_norm は ll / 選択肢の文字数)。実施中

## 生成プローブ
- カード例 "Photosynthesis converts solar energy into chemical energy by" greedy 32トークン: 自然な継続を生成（load 9.43秒, 生成 8.20秒/32tok, 共有vCPU・FP32・2スレッド時）
