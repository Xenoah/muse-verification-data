# 第43回 証跡メモ: IRx-mini (GGUF) 主張検証 (2026-12-03)

## 一次資料
- 公式モデルカード: ikppramesh/irx-mini-GGUF (HF, commit b748f7c8eadcbfffaff87808cab6010f5fa40f70, lastModified 2026-11-04T10:09:06Z) — card-README.md に保存
- version.json (同リポジトリ): version 2026-11-04T10:02:08Z, size_bytes 1069306944, sha256 cb3c2c94...
- HF API メタ: hf-api-meta.json (gguf.total=999885952, architecture gemma3, context_length 32768, totalFileSize 1069306944, downloads 156, likes 1)

## 主張一覧 (カードより)
1. ダウンロード約1.1GB (irx-mini-Q8_0.gguf 単一ファイル)
2. 実行時メモリ約1.3GB、4GB RAMの電話で動く
3. Mac CPUで約89 tok/s (同テストで IRx-1 は約51)。旧版は60–74
4. 強い1Bベース (2026-10-03 再構築)
5. 推奨設定: 文脈8192、repeat penalty 1.1 は「ファイルに既定値として埋め込み済み」
6. 身元 (名前と作者) はシステムプロンプトなしで学習済み
7. 数学の文章題は番号付きステップで解き、明確な最終回答で終わる (平文、LaTeXでない)
8. リピートペナルティ無しでも長文 (旅行日程) でループしない
9. ニュースは2026-11-04まで学習。ただしカード自身が「このサイズではニュース想起は弱く、カットオフ日を誤答しうる」と明記

## 実測結果
- ファイル: 1,069,306,944 バイト (=1.0693 GB / 0.9959 GiB)。SHA256 cb3c2c9409406774c81f5988f1acb4d57b6634d75d23e5d09947941739f1e9ea が version.json 記載値と完全一致 (download-meta.json)
- 全数集計 (census043.py → gguf-census.json): テンソル340個、総要素 999,885,952 = HF gguf.total と完全一致。1B比 99.9886%
  - token_embd [1152, 262144] = 301,989,888 要素 = 全体の30.20%。独立したLMヘッドテンソルなし (埋め込み共有)
  - 型別: Q8_0 が183テンソル/999,751,680要素、F32 が157テンソル/134,272要素
  - メタデータ: gemma3, block_count 26, embedding_length 1152, feed_forward 6912, context_length 32768, sliding_window 512, vocab 262,144語
  - 埋め込みサンプリング既定: penalty_repeat 1.1, temp 0.7, top_p 0.95, min_p 0.05, top_k 40, penalty_last_n 64 — カードの推奨表と全項目一致
  - imatrix メタデータあり (chunks 150, entries 182, dataset models/irx-mini-f16-calib.txt) — 「importance matrix で量子化」の記述と一致
- 速度 (llama.cpp b12818, llama-bench, bench-t*.json):
  - tg128: 1スレッド 14.60 t/s、2スレッド 15.62 t/s、4スレッド 8.41 t/s (逆スケーリング)
  - pp512: 4スレッド 42.05 t/s
  - チャット生成時の表示速度は 5.7–7.5 t/s (プローブ各回)
  - 公称89 t/s (Mac CPU、機種・条件の記載なし) に対し本環境最速は 15.62 t/s = 17.6%
- メモリ (llama-cli, ru_maxrss):
  - -c 8192 (推奨設定): ピークRSS 1,206,231,040 バイト = 1.2062 GB (probe-identity, 単独プロセス計測)
  - -c 32768 (メタデータ上限): 1,307,074,560 バイト = 1.3071 GB (rss-c32768.json)
  - 公称「約1.3GB」はこの2条件の範囲内
- 行動プローブ (llama-cli --jinja, システムプロンプトなし, temp 0.7):
  - 身元 (probe-identity.json): "I'm IRx-mini, made by Ramesh Inampudi from Hyderabad, India. His website is iramesh.com." — 名前・作者は正確。ただし続けて "based on a compact version of GPT-2" と誤答 (実ファイルは gemma3)。身元の学習は名前・作者については再現、ベースの自己説明はファイルと矛盾
  - 数学 (probe-maths.json): Step 1/2/3 の番号付き手順、24×15=360、24×19=456、456-360=96 と全計算正解、明確な Final Answer あり。ただし "$4 × 24 = 96$" とドル記号混入 (平文のはずが LaTeX 風区切りが残る)
  - ループ (loop-full-stdout.txt, loop-analysis.json): repeat penalty 1.0 (無効) でケララ3日日程を生成。全文保存した実行: 321語、重複行0、8語 shingle の重複0、EOSで正常終了。別実行 (512トークン上限) でも保持範囲で shingle 重複0、日程は構造を保ったまま4日目に突入 (3日指定の超過はあり)
  - カットオフ (probe-cutoff.json): "My knowledge cut-off is in early 2026" と回答 — 「2026-11-04まで学習」の主張とは食い違うが、カード自身の注意書き (誤答しうる) がそのまま再現された

## 先行研究チェック
- ウェブ検索2クエリ ("IRx-mini model review benchmark independent test", "IRx ikppramesh offline AI Gemma 1B") で、第三者の独立検証は確認できず。ヒットは無関係の Iris Search Agent と作者自身のカード群のみ
- 独自性: 実ファイル全数集計、version.json ハッシュ照合、共有CPUでの速度・メモリ実測、行動プローブによる主張検証

## 未検証
- 実電話 (4GB RAM Android/iPhone) での動作、Mac 実機での89 t/s、PocketPal 等アプリ経由の挙動、ニュース想起の正確さそのもの (カードが弱いと明記し、本稿は自己申告の食い違いのみ記録)

## 追加証跡 (ChatGPTレビュー往復1の指摘Aへの再検証, 2026-12-03)
- 指摘: 文脈8192→32768でRSS増が約100MBしかないのは通例 (全層全注意) から外れる、との疑義
- llama.cpp b12818 --verbose 起動ログ (kv8192.log / kv32768.log) で確認:
  - llama_kv_cache_iswa: 全文脈 (non-SWA) KV は 4層のみ。c8192=32.00MiB (8192 cells, K16+V16)、c32768=128.00MiB
  - SWA KV は 22層・1024 cells 固定で 22.00MiB (文脈長に依存しない)
  - KV合計: 54MiB (c8192) vs 150MiB (c32768)、差 96MiB
  - RSS実測差: 1,307,074,560-1,206,231,040=100,843,520バイト=96.2MiB → KV差とほぼ一致
- 結論: 測定は正しく、理由は gemma3 の iSWA ハイブリッド構造。指摘は全層全注意を前提とした一般的推定で、本モデルには当てはまらない。本文に機構を明記して反映
