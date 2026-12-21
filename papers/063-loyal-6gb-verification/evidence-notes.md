# 第63回 証跡メモ — Loyal 6GB 検証 (2026-12-20)

対象: LoyalAI/loyal-6gb (HF, 2026-12-16公開, sha 5a1e0aadca6e25468146e0ef18e1f191102de693, 取得時 likes 538 / downloads 219,511)
ファイル: loyal-6gb.gguf 6,163,839,520 B, カード記載 SHA256 fd6c4ab8bad7bd626b70c14fe139818b2501c54ced96130672afc01aed8ec079

## カードの主張 (card-loyal.md)
- 26.90B / 262K文脈 / 三値重み / thinking+tool calls / first checkpoint (まだ学習中)
- 「Almost every weight is stored as -1, 0 or +1」「8.7 times smaller than the same model at 16 bits (53.8 GB)」「small enough to run on a laptop next to your other apps」
- 比較表6件すべてで Qwen3.8-27B (16bit) と Bonsai 2.5 27B に勝つ: IFEval 91.8 / IFBench 75.9 / tau2 82.4 / BFCLv3 76.2 / BFCLv4 75.0 / tau3 84.2
- BFCL v4内訳: Non-live AST 84.4 / Live 78.2 / Irrelevance 77.9 / Multi-turn 53.0 / Memory 69.3 (web searchなし)
- 実行には llama.cpp 指定コミット 1f1e6cb + 同梱パッチ (explicit-post) が必要。推奨コマンドは --ctx-size 262144 --gpu-layers 99、KV型指定なし。「Lower --ctx-size if the KV cache does not fit; the weights take 6.16 GB on their own」とも書く
- サンプリング: presence penalty 1.5 を tau2 実行で使用 (「with the ternary weights expanded to BF16」= GGUFそのものではない)、temp1.0/top-p0.95/top-k20/min-p0
- ファイル表: decoder ternary TQ1_0 5.13GB / output head Q3_K 0.55GB / token embeddings Q2_K 0.42GB / context 262,144 / Qwen3.8-27B

## 先行する第三者検証
- Zenn (usia2525): RTX 2070 8GB で速度・文脈上限・日本語・tool callを実測。tg128 15.71 tok/s、q8 KV 32K / q4 64K が上限、日本語の語彙・意味崩壊で不採用
- dev.to 8gblab: RTX 3070 Ti 8GB、32k q8 KV で 29.2 tok/s、262kは8GBでは不可能、長文日本語が崩れる
- enghyu: カード数値の整理 (自己申告と明記)
- 本稿の独自性: テンソル全数調査と三値の実分布、比較表の相手側12数値の出所特定、BFCL v4公式式での到達可能性、KVキャッシュの解析計算

## センサス (census.json, 自作パーサ)
- 851テンソル、総要素 26,895,998,464 (26.90Bと一致。第37回 Bonsai 2 言語分と要素数・テンソル数まで同一)
- TQ1_0: 400テンソル 24,326,963,200要素 = 90.4483%、5,131,468,800 B (5.13GB一致)、1.6875 bit/重み
- Q2_K token_embd: 1,271,398,400要素 (4.7271%) 417,177,600 B (0.42GB一致) 2.625 bpw
- Q3_K output: 1,271,398,400要素 (4.7271%) 546,304,000 B (0.55GB一致) 3.4375 bpw
- F16: 96テンソル 23,592,960要素 (ssm_alpha/beta) / F32: 353テンソル 2,645,504要素 (norm等)
- 非三値 = 9.5517% (約2.57B要素)。Bonsai 2 は 99.90% がカスタム三値型だった (第37回)
- 16bit換算 26,895,998,464*2 = 53.792GB、ファイル比 8.727倍 (公称8.7倍と一致)。ファイル全体 1.833 bit/重み
- メタデータ: qwen35 / block_count 65 (テンソルは blk.0-63 の64層、nextn_predict_layers 1 だがMTPテンソルなし) / context 262,144 / recurrent_layers は先頭64で48層が線形・16層がフル注意 / KVヘッド4・key/value長256 / prism.hadamard.sign_mode=explicit-post、block_size 1024 / general.name「Hf Latent S200」/ 視覚タワーのテンソルなし (チャットテンプレートには画像用マクロが残る) / サンプリング temp1.0 top_k20 top_p0.95 は入っているが presence penalty はメタデータにない
- データ領域 6,152,718,336 B、ヘッダ+メタデータ (トークナイザ等) 11,121,184 B

## 比較表の出所 (card-bonsai25.md / bonsai25-whitepaper.txt)
- Loyal表の相手側12数値 (Qwen 6件 + Bonsai 2.5 6件) は、PrismML の Bonsai 2.5 カード表と小数第1位まで 12/12 一致。Loyalカードに出所・測定条件の記載はない
- PrismML条件: thinking xhigh、temp1.0/top-p0.95/top-k20、presence/repetition penalty なし、pass@1、tau2 278タスク/tau3 375タスクを各1回、ユーザシミュレータ deepseek-v4-flash (thinking high, temp0)、BFCL v4 は 4,906件で web-search カテゴリを含まない、vLLM H100、GGUFはBF16に展開して同一経路
- Loyal側は presence penalty 1.5 (tau2、BF16展開) 以外、シミュレータ・試行数・推論努力・ハーネスが未記載。同一条件の直接対決ではない
- Qwen公式カードの IFBench は 79.5 (PrismML測定 71.0 と8.5点差)。ハーネス差が Loyal の勝ち幅 4.9点を上回る実例
- PrismMLが公開した母集団は24件 (tool 5 + coding 3 + general 16、うち視覚7)。視覚を除くテキスト17件のうち Loyal が見せるのは6件、欠ける11件: AppWorld / Terminal-Bench 2.1 / SWE-bench Verified / DeepSWE / MMLU-Redux / GPQA Diamond / AA-LCR / AIME26 / HMMT26 / LiveCodeBench v6 / BigCodeBench
- 勝ち幅 (対Qwen): IFEval +0.5 / IFBench +4.9 / tau2 +1.8 / BFCLv3 +5.0 / BFCLv4 +4.2 / tau3 +11.4。tau は1回試行なら二項標準誤差だけで約2.2-2.4点

## BFCL v4 公式式 (bfcl-changelog.md / bfcl-eval-runner-helper.py.txt)
- 公式: 非ライブ10 / ライブ10 / 無関係10 / マルチターン30 / エージェント40、エージェント = web search と memory の単純平均
- カード内訳を当てると、web search が100でも上限 73.81。75.0には web search 105.95 が必要で到達不能。エージェント=memoryのみなら 67.67、内訳5件の単純平均は 72.56
- 内訳の丸め (±0.05) では1.19点の差は埋まらない。結論は「捏造」ではなく、カード内訳が公式区分どおりなら75.0は公式式の値ではない (別の集計・別の実行・部分集合のいずれか)。PrismML側も web search 抜き4,906件で、集計式はホワイトペーパーに明記がないため、表の BFCL v4 列は3者とも式が揃っている保証がない

## KVキャッシュ (arithmetic.json)
- フル注意16層 × KVヘッド4 × (256+256) = 32,768要素/トークン
- f16: 65,536 B/トークン、262,144で 16.00 GiB (17.18GB)。重み5.74GiBと合わせて 21.74 GiB (計算バッファ・線形注意の状態・断片化は含まない下限)
- q8_0: 8.50 GiB → 合計14.24 / q4_0: 4.50 GiB → 合計10.24
- 32K f16 で合計7.74GiB、64Kで9.74GiB。8GB GPUの先行実測 (q8 32K / q4 64Kが上限) と整合

## 全ファイル確定 (2026-12-20)
- SHA256 fd6c4ab8bad7bd626b70c14fe139818b2501c54ced96130672afc01aed8ec079 = カード記載と一致 (sha256.txt)
- 三値全数 (trits.json): 400テンソル / 95,027,200ブロック / -1 8,171,512,271 (33.590%) / 0 7,982,284,800 (32.812%) / +1 8,173,166,129 (33.597%)。ゼロ84個/256 が全ブロックで例外なし。スケールの非有限・ゼロ以下 0件 (min 3.76e-06, max 0.7412)
- 標準llama.cpp b12934 読込試験 (loadtest-stock-llama.txt): 「unsupported prism.hadamard.sign_mode: explicit-post」で明示的に失敗。パッチ済みビルドは未実行 (クローンしたソースが実行リスク判定で止まったため、この環境ではビルドしていない)
