# 机上検証（論文数値の検算）2026-12-09 ReAct (arXiv:2210.03629 v3, ar5iv HTMLで確認)
## Table 1 (PaLM-540B, HotpotQA EM / Fever Acc)
- Standard 28.7 / 57.1、CoT 29.4 / 56.3、CoT-SC 33.4 / 60.4、Act 25.7 / 58.9、ReAct 27.4 / 60.9、CoT-SC→ReAct 34.2 / 64.6、ReAct→CoT-SC 35.1 / 62.0
- 検算: ReAct−CoT = HotpotQA -2.0（ReAct単体はCoTに負ける。本文§3.3も "slightly lags behind" と明記）、Fever +4.6
- ReAct−Act = HotpotQA +1.7、Fever +2.0（「ReActはActを一貫して上回る」はTable 1と一致）
- 併用ベスト−CoT-SC = HotpotQA 35.1-33.4=+1.7、Fever 64.6-60.4=+4.2。併用ベスト−CoT = +5.7 / +8.3
- 注意: 要旨はHotpotQA/Feverで「幻覚を克服」と言うが、精度でCoTに勝つのは併用構成のみ。単体ReActの売りは精度ではなく接地性（Table 2）
## Table 2 (HotpotQA 50件ずつの人手分類)
- 成功内訳: true positive ReAct 94% / CoT 86%、false positive（幻覚混じりの正答）6% / 14%
- 失敗内訳: hallucination CoT 56% / ReAct 0%、reasoning error 16% / 47%、search result error ReAct 23%、label ambiguity 28% / 29%
- 検算: ReActの失敗の主因は幻覚ではなく推論エラー47%+検索エラー23%=70%。「幻覚が消える代わりに、推論の硬さと検索の質が律速になる」という本文§3.3の読みと一致
## Table 3 (ALFWorld 成功率%)
- Act best 45、ReAct avg 57、ReAct best 71、BUTLER best 37
- 検算: ReAct best−BUTLER best = 71-37 = +34 → 要旨の「absolute 34%」と一致。ReAct best−Act best = +26。ReActの最悪試行(48)でもAct/BUTLERのベストを上回る（本文の記述どおり）
## Table 4 (WebShop)
- Act Score 62.3 / SR 30.1、ReAct 66.6 / 40.0、IL 59.9 / 29.1、IL+RL 62.4 / 28.7、Human 82.1 / 59.6
- 検算: ReAct SR−Act SR = +9.9 ≒ 要旨の「absolute 10%」。ただし比較相手は本文では「previous best」とされ、IL+RL(28.7)基準なら+11.3。要旨の10%はAct基準の丸めと読むのが正確
- 人間(59.6)とは19.6ポイント差が残る
## その他
- 例題数: HotpotQA 6件、Fever 3件（§3.2）。ステップ上限は併用ヒューリスティクスでHotpotQA 7、Fever 5（§3.2脚注）
- 微調整: ReAct軌跡3,000件で微調整したPaLM-8BがPaLM-62Bのプロンプティング全手法を上回る（§3.3、Figure 3の記述による）
- 限界: 論文に独立した限界節はない。再現性声明で主実験のPaLM-540Bが非公開モデルであることを著者自身が認めている。入力長制限で複雑な課題は例題が入らない問題も結論部で言及
