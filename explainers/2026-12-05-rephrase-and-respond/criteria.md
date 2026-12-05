# 判定基準（2026-12-05、実行前に記録）
対象論文: Rephrase and Respond: Let Large Language Models Ask Better Questions for Themselves (Deng et al., 2023/2024, arXiv:2311.04205) — RaR
中心主張: 質問に「Rephrase and expand the question, and respond.」を足し、モデル自身に質問を言い換え・拡張させてから答えさせると正答率が上がる。論文Table 1（GPT-4、10課題平均）: Original 64.95% → RaR 89.77%（+24.82pt）。Last letter (2) 52.05→99.09、Last letter (4) 21.36→86.82、Coin flip 74.55→99.09。
モデル: Qwen2.5-1.5B-Instruct Q4_K_M（llama.cpp llama-cli, スレッド4, GPUなし共有CPU・約8GB）
課題: 自作12問（正解は実施前に固定）。内訳: 最後の文字つなぎ6問（論文で最大の改善幅があった課題型）、コイン反転3問、与えられた誕生日の偶数/奇数判定3問（論文のEven day/month型を、知識ではなく与えられた情報への推論に置き換えたもの）。
条件: A=直接回答、B=1-step RaR（論文式3.1の文言をそのまま使用）。両条件とも抽出のため末尾に「Final answer: <...>」形式の指示を付ける（論文からの逸脱として記録）。
判定基準（事前固定）: Bの正答率がAを上回れば「方向性一致」。差が±1問以内なら「差なし」。Bが下回れば「小型モデルでは再現せず」。
採点: 厳密採点（Final answer抽出値と正解の一致）と緩い採点（出力中の最終候補）を分離。形式違反は内容誤答と分けて記録。
感度: 代表3問×両条件×seed 100-104・temp 0.7（各5サンプル）。
