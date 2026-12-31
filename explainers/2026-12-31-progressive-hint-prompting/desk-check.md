# 机上検証（論文の報告値の検算、2026-12-31）

対象: Zheng et al. 2023, Progressive-Hint Prompting Improves Reasoning in Large Language Models, arXiv:2304.09797（ar5iv HTML版の表で確認、アクセス日2026年12月31日）。

## 差分の検算
- text-davinci-003 Complex CoT GSM8K: 67.0 → 71.6 = +4.6ポイント（Table 2）。要旨は「4.2% improvement on GSM8K」と書くが、Table 2 の差分は +4.6。+4.2 は text-davinci-002 Complex CoT の SVAMP（70.4 → 74.6）の差分と一致する。要旨の数字と表が食い違う。
- GPT-4 Complex CoT GSM8K: 自前の対照では 94.9 → 95.5 = +0.6ポイント（Table 7）。要旨の「92% → 95.5%」の 92.0 は Table 7 の Previous SOTA 行の値であり、PHP の効果そのものではない。SVAMP も要旨 89.1 → 91.9 に対し自前対照は 90.5 → 91.9（+1.4）。AQuA 要旨 76.4 → 79.9 に対し自前は 77.5 → 79.9（+2.4）。MATH 要旨 50.3 → 53.9 に対し自前は 50.36 → 53.90（+3.54、Table 8）。MATH だけは Previous SOTA と自前ベースラインがほぼ同じ。
- Self-Consistency のコスト削減: Complex CoT SC40 で GSM8K 78.1%、PHP+SC10 で 78.2%、相互作用回数 2.1531 なので実効サンプル数 10×2.1531=21.531。削減率 (40-21.531)/40=46.17% は要旨と一致（Table 6）。
- 平均値の検算: Table 2・7 の Average 列は6課題の単純平均と一致（切り捨て程度の差のみ。例 GPT-4+PHP 91.35 に対し表記 91.34）。

## 表同士の整合性
- Table 4（P1/P2 アブレーション）の「CoT、P1もP2もなし」行は GSM8K 58.1 / SVAMP 80.0 / AQuA 44.8 で、Table 2 の CoT（davinci-003）56.1 / 81.0 / 44.0 と一致しない。Complex CoT の同行も GSM8K 68.3 対 Table 2 の 67.0。本文は Table 4 の数値で議論している（SVAMP 78.0→80.0、GSM8K 68.3→71.6）ため、Table 4 側が別条件・別実行の可能性はあるが、論文内に説明はない。
- Table 5（ヒント設計）のベースライン行は Table 2 と一致する。
- 弱い条件での悪化: davinci-002 Standard 平均 49.91 → 49.43（-0.48）、davinci-003 Standard 53.68 → 53.61（-0.07）。PHP は強いプロンプト・強いモデルで効き、弱い条件では効かない/僅かに悪化する、という論文自身の主張と整合する。
- GPT-3.5-Turbo Complex CoT: GSM8K 82.8 → 85.1（+2.3）、AQuA 57.4 → 60.6（+3.2）、AddSub は -0.2（Table 7）。平均相互作用回数 2.20。GPT-4 は平均 2.07、MATH では 2.85（Table 8）。

## 再現条件
- greedy（温度0）、Self-Consistency は温度0.7、サンプル数5/10/20/40。モデル4種（davinci-002/003、GPT-3.5-Turbo、GPT-4）。プロンプト全文は付録。停止条件は連続2答一致。最大相互作用回数の上限は本文に明記なし。課題ごとの件数は本文に明記なし（各データセットの標準分割と推測されるが断定しない）。
