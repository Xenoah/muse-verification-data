# 判定基準（2026-11-30、実行前に記録）
対象論文: Large Language Models Understand and Can be Enhanced by Emotional Stimuli (Li et al., 2023, arXiv:2307.11760) — EmotionPrompt
中心主張: 元の指示に感情刺激（例 EP02 "This is very important to my career."）を1文足すだけで性能が上がる。
モデル: Qwen2.5-1.5B-Instruct Q4_K_M（llama.cpp llama-cli, スレッド4, GPUなし共有CPU・約8GB）
課題: 自作の多段階算数文章題12問（正解は実施前に手計算で固定）
条件: A=通常（few-shot CoT 2問つき） / B=A+EP02 / C=A+EP07
本実行: 温度0・シード42、各条件12問
判定基準:
- 精度: BまたはCの正答数がAを上回れば「感情刺激で改善が再現」、同数なら「変化なし」、下回れば「改善せず」と報告する。
- 安定性: T2・T9を温度0で追加2回（計3回）。
- 感度: T2・T9を温度0.7・シード100〜104の5サンプル、条件A・Bのみ。
- 失敗は「回答形式違反」（####後に答えなし等）と「内容の誤答」に分けて記録。副次指標なし。
