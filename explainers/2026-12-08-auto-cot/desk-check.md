# 机上検証 2026-12-08 Auto-CoT (arXiv:2210.03493 v5, ar5iv HTMLで確認)
## Table 3（GPT-3 text-davinci-002、精度%）の検算
- Auto-CoT − Zero-Shot-CoT: MultiArith 92.0-78.7=+13.3 / GSM8K 47.9-40.7=+7.2 / AddSub 84.8-74.7=+10.1 / AQuA 36.5-33.5=+3.0 / SingleEq 87.0-78.7=+8.3 / SVAMP 69.5-63.7=+5.8 / CSQA 74.4-64.6=+9.8 / StrategyQA 65.4-54.8=+10.6 / Letter 59.7-57.6=+2.1 / Coin 99.9-91.4=+8.5。全10課題でプラス。
- Auto-CoT − Manual-CoT: +0.3 / +1.0 / +3.5 / +0.7 / +0.4 / +0.6 / +0.9 / 0.0 / +0.7 / +2.7。全10課題で同等以上（最小はStrategyQAの同点0.0）。要旨の「consistently matches or exceeds」はTable 3と一致。
- 注意: 差の大半は1ポイント未満〜3.5ポイントで、「手書きを超えた」というより「手書きに追いついた」が正確な読み。Auto-CoTは3回のランダム実行の平均（§5.2）。
## Table 4（Codex）の例外
- GSM8K 62.8 vs Manual 59.4 (+3.4)、AddSub 91.9 vs 84.6 (+7.3) だが、MultiArith は 93.2 vs 96.8 (-3.6) と手書きに負ける。論文本文も「still competitive」と表現を抑えており、要旨の主張はGPT-3の結果（Table 3）に限るのが正確。
## Table 1（サンプリング法の比較、§3）
- Retrieval-Q-CoT は MultiArith 82.8 で Random-Q-CoT 86.2 に負ける。ただし GSM8K 48.0 / AQuA 39.7 は注釈付き（学習セットの注釈付きチェーン使用時）で、条件が違う。MultiArith の比較だけが「自動生成チェーン同士」の素の比較。
- Zero-Shot-CoT の素の数字（78.7/40.7/33.5）は Table 3 と一致。
## その他の確認
- frequent-error cluster: MultiArith 600問を8クラスタに分けた際、Cluster 2 の Zero-Shot-CoT エラー率 52.3%（§3.2）。
- 多様性サンプリングの理論的見積もり: 誤りが1クラスタに集中するなら、8クラスタから1問ずつ取れば正しい例題だけになる確率は 7/8=87.5% 超（§3.3）。これは仮定の上での見積もりで、実測値ではない。
- 誤った例題への耐性: MultiArith で誤例題が50%でも Auto-CoT は有意に劣化しない（§5.5, Figure 6）。In-Cluster Sampling との比較。
- ヒューリスティクス: 例題に採用する質問は60トークン以下、推論ステップ5以下（§4.2）。
- 例題数 k: 既定8（AQuA・Letter は4、CSQA は7、StrategyQA は6）（§5.1）。
- 独立した「限界」節は無い。留保は本文に散在: 生成チェーンの誤りは完全には消えない、クラスタリングとヒューリスティクスは単純、評価は GPT-3（175B）が中心で Codex が補助。
