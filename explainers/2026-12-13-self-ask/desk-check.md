# 机上検証（2026-12-13）Self-Ask / Compositionality Gap (arXiv:2210.03350v3)
一次資料: arXiv HTML v3 を精読（要旨、§1〜§6、Table 1/2、付録の記述）。

## 論文の主要数値（出典箇所）
- Table 1（Davinci-002、正答率%）: Bamboogle Direct 17.6 / CoT 46.4 / Self-Ask 57.6 / Self-Ask+Search 60.0。2WikiMultiHopQA 25.4 / 29.8 / 30.0 / 40.1。Musique 5.6 / 12.6 / 13.8 / 15.2。Bamboogleは著者の人手判定、他は exact match。
- 構成ギャップ: GPT-3系でモデル規模（1B〜175B）によらず約40%で推移し、規模で縮まらない（§2、§6、Fig.1）。
- CC（Compositional Celebrities）: 「Let's think step by step」は InstructGPT-Davinci-002 / Davinci で 45.7% / 1.1%、Self-Ask は同モデルで 79.6% / 54.2%（§3）。
- Table 2（後日実施の別デプロイ）: Least-to-Most との比較。2Wiki Self-Ask 35.5%（平均569トークン）対 Least-to-Most 29.0%（844トークン）。Musique Self-Ask 16.3%（663）対 16.8%（1020）。論文は「30%以上速い」と述べる（トークン数ベース）。
- 形式の安定性: Bamboogle で最終回答が短答形式でなかった割合は CoT 40% に対し Self-Ask 17%、Self-Ask+Search 3%（§3.6）。

## 検算（自分で再計算）
1. Bamboogle: Self-Ask − CoT = 57.6 − 46.4 = +11.2ポイント（論文の「large 11% (absolute)」と一致）。Direct 比では 57.6/17.6 = 3.27倍。
2. 2Wiki: Self-Ask − CoT = +0.2ポイントと僅差。+Search で 40.1 − 30.0 = +10.1ポイント（論文の「sometimes by as much as 10% (absolute)」と一致）。
3. Musique: Self-Ask − CoT = +1.2ポイント。データセットで効果の大きさが大きく違う（Bamboogleだけ突出）点は本文の仮説（Bamboogleはバリエーションが大きく few-shot 例と似ていないため CoT の分解が効きにくい）と整合。
4. Table 2 のトークン削減: 2Wiki (844−569)/844 = 32.6%減、Musique (1020−663)/1020 = 35.0%減。「30%以上速い」はトークン数からの換算としては妥当。ただし Table 1 と Table 2 は実施日・デプロイが違い、2Wiki の Self-Ask 正答率自体が 30.0% → 35.5% に動いている（論文脚注6が明記）。表をまたいだ単純比較はできない。
5. 整合性チェック: 要旨の「gap does not decrease」は§6の「stays at around 40% for 1B to 175B」と一致。Self-Ask+Search の改善は3データセット全てで正（+2.4 / +10.1 / +1.4ポイント）。

## 机上検証の限界
- 構成ギャップの実測は CC データセットとサブ質問の設計に依存し、論文の Fig.1 の曲線そのものは第三者が数値表から再計算できる形では公開されていない（グラフのみ）。本稿では約40%という本文記述を引用に留める。
- Bamboogle は125問と小さく人手判定のため、11.2ポイント差の統計的な幅は本文だけでは検算できない。
