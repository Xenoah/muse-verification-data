# 机上検証（論文数値の検算）2026-12-10 USC (arXiv:2311.17311)
一次資料: ar5iv HTML v1 を全文確認。数値は Table 1〜6 と Figure 3 の記述に基づく。

## Table 1 数学推論（差分検算）
- PaLM 2-L GSM8K: Greedy 85.7 / Random 82.9 / SC 90.4 / USC 90.2
  - USC-Greedy = +4.5、SC-USC = +0.2（USCはSCに0.2ポイント差まで迫る）
- PaLM 2-L MATH: Greedy 30.8 / SC 37.9 / USC 37.4（USC-Greedy=+6.6、差0.5）
- gpt-3.5-turbo GSM8K: Greedy 73.4 / SC 78.5 / USC 77.8（USC-Greedy=+4.4、差0.7）
- gpt-3.5-turbo MATH: Greedy 33.2 / SC 38.0 / USC 38.1（USCがSCを+0.1上回る唯一のセル）
→ 「USCはSCと概ね同等」は4セル全てで差1.0以内であり表と一致。

## Table 2 コード生成（gpt-3.5-turbo）
- BIRD-SQL 実行精度: Greedy 42.4 / Random 41.9 / SC-Exec 45.6 / USC 45.5（差0.1）。有効効率スコアは USC 48.8 が SC-Exec 48.1 を +0.7 上回る
- ARCADE: Greedy 26.0 / Random 26.8 / SC-Exec strict 29.8 / fuzzy 30.3 / USC 30.1（fuzzyとの差0.2、strictより+0.3）
→ 「実行結果なしで実行ベース投票に匹敵」は表と一致。コードを実行せずに、実行して数えた場合とほぼ同じ答えに届く点が本論文で最も意外な結果。

## Table 3 要約（PaLM 2-L、自由形式のためSC適用不可）
- GovReport ROUGE-1: Greedy 38.8 / Random 38.5 / USC 40.2（+1.4）
- SummScreen ROUGE-1: Greedy 30.6 / USC 31.7（+1.1）。ただしBERTScoreは SummScreen で USC 58.3 が Greedy 58.7 を -0.4 下回る（全指標で勝つわけではない）

## Table 4 TruthfulQA（自由形式、SC適用不可）
- PaLM 2-L GPT-judge（真実性）: Greedy 62.1 / Random 62.9 / USC 67.7（+5.6）
- PaLM 2-L GPT-info（情報量）: 95.1 → 99.0（+3.9）
- gpt-3.5-turbo judge: 79.8 → 82.5（+2.7）。info は 99.7 → 99.6 で -0.1（論文も「有意でない」と明記）

## Table 5 順序頑健性
候補順を5回シャッフルしても標準偏差は小さい: GSM8K 89.7±0.3、MATH 37.3±0.2、TruthfulQA judge 68.3±0.6。位置バイアスへの懸念に対する著者らの回答。

## Table 6 選択基準の変更
「最も一貫した」→「最も詳細な」に変えると GovReport ROUGE-1 40.2→42.4（+2.2）、ROUGE-Lsum 35.1→36.9（+1.8）。選択の指示文自体が調整可能な部品であることを示す。

## Figure 3 サンプル数
USCはサンプル数増で概ね改善するが、GSM8Kでは16サンプルで 90.2→89.2 に低下。著者らは長文脈の理解と数え上げ能力の限界を理由に挙げ、8サンプルを実用的なバランス点とする。

## 気づいた点
- 見出しに使える数字は「実行なしで実行ベース投票と同等（差0.1〜0.2）」と「自由形式で真実性+5.6」が最も強い。ただし要約のBERTScoreやTruthfulQA infoのように、USCが全指標で勝つわけではないセルも表の中に正直に存在する。
- USCとSCの選択一致率は両者の正答率自体を上回る（§4.4）という記述が、「一貫性の判定は正しさの判定より易しい」という著者らの解釈の根拠。
