# 判定基準（2026-12-13、実行前に記録）
対象論文: Measuring and Narrowing the Compositionality Gap in Language Models (Ofir Press, Muru Zhang, Sewon Min, Ludwig Schmidt, Noah A. Smith, Mike Lewis, 2022/2023, arXiv:2210.03350v3)
中心主張: (1) モデルは部品の事実（1ホップ質問）には答えられても、それを組み合わせた複合質問（2ホップ）に答えられない「構成ギャップ」が約40%あり、モデル規模を上げても縮まらない。(2) Self-Ask（自分に follow-up 質問を明示的に立てて答えてから最終回答を出す）は CoT を上回る。Bamboogle で Direct 17.6% / CoT 46.4% / Self-Ask 57.6% / Self-Ask+検索 60.0%（Table 1）。2Wiki 25.4/29.8/30.0、Musique 5.6/12.6/13.8。
モデル: Qwen2.5-1.5B-Instruct Q4_K_M（llama.cpp llama-cli, スレッド4, GPUなし共有CPU・約8GB）
課題: 2ホップ複合質問6本（各問に検証済みの2つのサブ質問と正解を持つ。自作、measure.py内に固定）。
条件（本測定、温度0.7、シードを試行ごとに変える、各条件×各問5サンプル）:
- Direct: 短い答えだけを出させる。
- CoT: 段階的に考えさせ、最後に「So the final answer is:」で答えさせる。
- Self-Ask: 論文§3.1の足場（Are follow up questions needed here: Yes / Follow up: / Intermediate answer: / So the final answer is:）を指示し、follow-upを明示させてから最終回答を出させる。
サブ質問測定（構成ギャップ用、温度0.0、決定的条件のため各3回）: 各問の2つのサブ質問を Direct（短答）で個別に聞く。
採点:
- 最終回答の抽出: 「final answer is:」以降を優先し、無ければ出力全体を対象にする。抽出方法は measure.py の score() に固定。
- 正解判定: 正規化したテキストに正解語句（許容表記のいずれか）が含まれるか。ただし形式違反（最終回答マーカーが無い、宣言した回答が自らの導出と矛盾する等）は内容の誤答と分けて目視で記録する。キーワード一致は生データとして残し、最終的な内容判定は目視で確認する。
判定基準（事前固定）:
- Self-Ask の正答率が CoT より高く、かつ Direct より高い → 「方向性一致」
- Self-Ask が Direct より高いが CoT 以下 → 「効果は限定的（分解の効果はあるが足場の優位は再現せず）」
- Self-Ask が Direct 以下 → 「再現せず」
- 構成ギャップ: サブ質問の両方に正答できた試行ペア相当の割合に対し複合質問（Direct）で落とす割合を、論文の定義に倣って集計して報告する（小規模のため参考値）。
生成上限: Direct 48トークン、CoT 192トークン、Self-Ask 224トークン、サブ質問 48トークン。
注意: 小型モデル・6問の方向性チェックであり、論文（Davinci-002、125〜218問等）の厳密な再現ではない。
