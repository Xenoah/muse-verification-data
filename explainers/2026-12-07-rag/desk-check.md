# 机上検証 2026-12-07 RAG (arXiv:2005.11401, ar5iv HTMLで照合)
## Table 1 (Open-Domain QA, Exact Match) の差分検算
- NQ: RAG-Sequence 44.5。closed-book T5-11B 34.5 との差 +10.0。抽出型DPR 41.5 との差 +3.0。T5-11B+SSM 36.6 との差 +7.9。
- 付録の記述: パラメータ数が近いT5-large (770M) はNQ 28.9で、RAG-Sequence 44.5との差は +15.6。本文の主張と一致。
- TQA: 標準split RAG-Seq 56.8 / RAG-Tok 55.2 で、DPR 57.9 を下回る（-1.1 / -2.7）。TQA-Wiki splitでは RAG-Seq 68.0 で T5-11B+SSM 60.5 を +7.5 上回る。本文「SotAはT5-comparable splitでのみ」という留保と一致（全splitで最良ではない）。
- WQ: RAG-Tok 45.5 が最良、RAG-Seq 45.2。T5-11B+SSM 44.7 との差は +0.8 / +0.5 と僅差。
- CT: RAG-Seq 52.2、DPR 50.6 との差 +1.6。
## Table 2 の検算
- MS-MARCO: RAG-Seq BLEU-1 40.8 vs BART 38.2 = +2.6、Rouge-L 44.2 vs 41.6 = +2.6。§4.2の「2.6 points」記述と一致。
- FEVER 3-way: SotA 76.8 に対し RAG-Tok 72.5、差 4.3。本文「within 4.3%」と一致。BART 64.0 との差は +8.5。
- FEVER 2-way: gold evidence使用の SotA 92.2 に対し RAG-Tok 89.5、差 2.7。本文「within 2.7%」と一致。
- Jeopardy Q-BLEU-1: RAG-Tok 22.2 vs BART 19.7 = +2.5。人手評価（Table 4）: 事実性でRAGが良い 42.7% vs BARTが良い 7.1%（452ペア）。
## その他の数値
- 索引: 2018年12月Wikipediaを100語チャンクに分割し21M文書（§3）。訓練時 top-k は 5 または 10。
- 生成器 BART-large 400Mパラメータ。検索器はDPR初期化、文書エンコーダは固定しクエリエンコーダのみ微調整（§2.4）。
- NQで「検索文書のどれにも正解が含まれない場合でも11.8%正答」（§4.1）。抽出型なら0%になるケース。
- FEVER検索品質: top-1文書がgold記事 71%、top-10内にgold記事 90%（§4.4）。
- Hot-swap（§4.5）: 2016/2018で変わった世界のリーダー82件。適合索引では2016年版70%・2018年版68%正答、不一致索引では12%（2018索引×2016リーダー）・4%（2016索引×2018リーダー）。
- Ablation（Table 6, dev）: 密検索 vs BM25（NQ RAG-Seq 44.0 vs 31.8）と学習済み検索の効果が大きい。FEVERだけBM25が良い例外。
- 留意: Table 2のレンダリングではRAG-SequenceのFEVER列が空欄に見えるが、これは2行モデルの表組みのためで、本文記述（4.3%以内）はRAG-Tok 72.5で裏が取れる。
