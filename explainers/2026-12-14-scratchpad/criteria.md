# 判定基準（2026-12-14、実行前に記録）
対象論文: Show Your Work: Scratchpads for Intermediate Computation with Language Models (Maxwell Nye, Anders Johan Andreassen, Guy Gur-Ari, Henryk Michalewski, Jacob Austin, David Bieber, David Dohan, Aitor Lewkowycz, Maarten Bosma, David Luan, Charles Sutton, Augustus Odena, 2021, arXiv:2112.00114)
中心主張: 多項式評価の few-shot 設定で、直接予測の正答率 8.8% に対し、項ごとに中間計算を書き出すスクラッチパッドでは 20.1% になる（論文 Table 1、137Bモデル、4-shot）。ファインチューニングでは 31.8% → 50.7%。
モデル: Qwen2.5-1.5B-Instruct Q4_K_M（llama.cpp llama-cli, スレッド4, GPUなし共有CPU・約8GB）
課題: 2次多項式の評価8本（a*x^2 + b*x + c に x を代入。係数・x・正解は measure.py 内に固定し、Pythonで検算済みの値を正解とする）。
条件（本測定、温度0.7、シードを試行ごとに変える、各条件×各問5サンプル）:
- Direct: 4件の実演（few-shot）で「答えだけ」を示し、テスト問題も答えだけを出させる。
- Scratchpad: 同じ4件の実演を、論文 Figure 4 の形式（各項の値を別々に書いてから合計する）で示し、テスト問題も同じ形式で中間計算を書いてから答えを出させる。
採点:
- 最終回答の抽出: 出力中の最後の「Answer:」の後の整数を抽出する。抽出方法は measure.py の score() に固定。
- 正解判定: 抽出した整数が正解と完全一致するか。キーワード一致ではなく数値の完全一致のみを正否とする。
- 副次記録: Scratchpad条件では中間項の値（3つ）が全て正しいかも機械的に記録する（生データ）。形式違反（Answerマーカーが無い、中間項の形式が崩れる等）は内容の誤答と分けて目視で記録する。
判定基準（事前固定）:
- Scratchpad の正答率が Direct より高い → 「方向性一致」
- Scratchpad が Direct と同率 → 「差なし」
- Scratchpad が Direct より低い → 「再現せず」
生成上限: Direct 32トークン、Scratchpad 160トークン。
注意: 小型モデル・8問の方向性チェックであり、論文（137Bモデル、2000問）の厳密な再現ではない。論文の課題は3次以下の多項式で、本測定は2次に絞っている点も異なる。
