# 机上検証 — Rephrase and Respond (arXiv:2311.04205 v2) 2026-12-05
一次資料: arXiv HTML (ar5iv) §3, §4.2 Table 1, §4.3, §5 Table 2, §6 Table 3/4, Figure 4/5。
- Table 1再計算: Original 10課題の単純平均 = 649.49/10 = 64.949 → 論文表示64.95と一致。RaR = 897.68/10 = 89.768 → 89.77と一致。差 +24.82pt、倍率 89.77/64.95 = 1.382倍。
- 課題別差分: Even day +39.04, Even month +25.86, Even year +32.38, Age 比較 +1.56, CSQA +1.36, Dates +5.96, Sports +4.99, Last letter(2) +47.04, Last letter(4) +65.46, Coin flip +24.54。最も効くのは記号操作（最後の文字）で、知識系（Age/CSQA）は小幅 — 「質問の設計が悪い課題ほど伸びる」という著者のFigure 4コメントと整合。
- Table 2: GPT-4言い換え vs Vicuna自己言い換え（Vicuna回答）: 全6課題でGPT-4言い換えが上（例 Dates 37.67 vs 32.79, Sports 73.64 vs 65.00）。「強いモデルの言い換えは弱いモデルにも効く」と整合。
- Table 4: 欠陥のあるfew-shot例（first letterの論理）では One-shot CoT 89.04/78.18、Four-shot 87.21/52.27 と悪化するが、RaR併用で 100/93.64、100/95.45 に回復。本文の主張と数値が一致。
- Table 3: Chinese Idiom は Original 32.38 → Zero-shot CoT 31.43（悪化）→ RaR 35.24。CoTが悪化しうる例として本文記述と一致。
- 整合性: 本文「almost 100%」は Last(2) 99.09 / Coin 99.09 と対応。Figure 4の記述とTable 1に矛盾なし。
- 注意: Table 1の列順は Day/Month/Year/Age/CSQA/Dates/Sports/Last(2)/Last(4)/Coin の順で読んだ。GPT-4の実験期間は2023-10-01〜10-30（脚注）。
