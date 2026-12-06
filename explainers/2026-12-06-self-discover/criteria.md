# 判定基準（2026-12-06、実行前に記録）
対象論文: Self-Discover: Large Language Models Self-Compose Reasoning Structures (Zhou et al., 2024, arXiv:2402.03620)
中心主張: 固定のCoTではなく、モデル自身に課題固有の推論構造を発見させ（Stage 1: SELECT→ADAPT→IMPLEMENT）、その構造に従って解かせると（Stage 2）正答率が上がる。論文Table 1: GPT-4で BBH 58→81（直接）/75→81（CoT比）、T4D 51→85/52→85、MATH 70.5→73/71→73。PaLM 2-Lでも同様。Self-Consistencyより10-40倍少ない推論計算で上回ると主張（§4.3、Figure 5、対象はBBHの2課題サブセット）。
モデル: Qwen2.5-1.5B-Instruct Q4_K_M（llama.cpp llama-cli, スレッド4, GPUなし共有CPU・約8GB）
課題: 自作12問の多段階文章題（算数）。正解は実施前に固定（itemsはmeasure.py内に記録）。論文で改善が「中程度」とされた算術・アルゴリズム系カテゴリに寄せた課題型。
条件: A=直接回答、B=ゼロショットCoT（Let's think step by step）、C=Self-Discover（Stage 1を同一モデルで課題タイプにつき1回だけ実行し、生成された構造を全問のStage 2に使う。論文の設計どおり）。
全条件共通: 抽出のため末尾に「Thus, the final answer is <number>」形式で終える指示を付ける（論文Appendix Bの評価形式そのもの）。
Stage 1の簡略化（逸脱として記録）: 推論モジュールは論文Table 2の39個から10個に絞った部分集合を使う。SELECT/ADAPT/IMPLEMENTのメタプロンプトは論文Figure 10の構造を簡略化した自作版。例示問題はラベルなし3問（論文どおり）。
判定基準（事前固定）: CがBとAの両方を上回れば「方向性一致」。CとBの差が±1問以内なら「CoTと差なし」。CがBを下回れば「小型モデルではCoTに対して再現せず」。
採点: 厳密採点（final answer抽出値と正解の数値一致）。形式違反（最終回答形式を守れない、上限到達で届かない等）は内容誤答と分けて記録。
感度: 代表3問×条件B・C×seed 100-104・temp 0.7（各5サンプル）。
生成上限: A/B 300トークン、C 450トークン（構造記入分を考慮。条件間の差として記録）。
