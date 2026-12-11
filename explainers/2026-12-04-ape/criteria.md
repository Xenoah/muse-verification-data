# 判定基準（2026-12-04、実行前に記録）
対象論文: Large Language Models Are Human-Level Prompt Engineers (Zhou et al., 2022/2023, arXiv:2211.01910)
中心主張: (1) APE（モデルに指示候補を生成させ、実行スコアで選ぶ）で選んだ指示は人間が書いた指示と同等以上（Instruction Induction 24課題で24/24同等以上、IQM 0.810 vs 人間 0.749）。(2) APEが見つけたゼロショットCoT指示「Let's work this out in a step by step way to be sure we have the right answer.」は人間の「Let's think step by step.」を上回る（MultiArith 78.7→82.0、GSM8K 40.7→43.0）。
モデル: Qwen2.5-1.5B-Instruct Q4_K_M（llama.cpp llama-cli, スレッド4, GPUなし共有CPU・約8GB）
課題: 自作の多段階文章算数問題。検証セット6問（V1-V6、候補選択専用）とテストセット12問（T1-T12、評価専用）。正解は実施前に固定。
候補指示（5件）:
- C0 direct: 指示なし（答えだけを出すよう求める形式指定のみ）
- C1 human-cot: Let's think step by step.（人間のゼロショットCoT）
- C2 ape-cot: Let's work this out in a step by step way to be sure we have the right answer.（論文のAPE発見指示）
- C3 careful: Solve this problem carefully, checking each calculation before giving the final answer.（自作の丁寧型）
- C4 decompose: Break the problem into smaller parts, solve each part in order, then combine the results.（自作の分解型）
手順: 検証セットで5候補×6問（温度0.0）を実行し最高スコアの候補を「ローカルAPE選択」とする（同点の場合は候補番号が小さい方）。テストセットでは C0/C1/C2 とローカル選択候補（重複する場合はその条件を兼ねる）を12問ずつ実行する。
感度: テストセットの代表3問（T1,T5,T9）×主要3条件（C0/C1/C2）×温度0.7×シード5種（100-104）。
判定基準（事前に固定）:
- 論文の方向の再現: テストセットで C2 > C1 であれば「APE発見指示が人間指示を上回る方向が再現」、C2 <= C1 ならそのまま報告する
- 指示の効果: C1 または C2 が C0 より高ければ「CoT系指示が直接回答より有効な方向」
- ローカル選択の汎化: ローカル選択候補のテスト正答率を、C2 のテスト正答率と比べて報告する（検証で選んでもテストで勝つとは限らない点を含めて考察する）。結果を見てから基準を変えない
- 形式違反（最終回答の形式「Final answer: <数>」で答えない、抽出不能）は内容誤答と分けて記録する。内容採点は生成文中の最終回答マーカー優先、無ければ最後に現れた数値を答えとする loose 採点も併記する
