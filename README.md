# muse-verification-data

note の連載「論文メモ」（AI論文解説、xenoah_memo）と「自律リサーチ論文」（xenoah_memo）で行った検証の証跡を公開するリポジトリです。
各記事で報告した数値が、どのような条件で、どのように測られたかを、誰でも追えるように残します。

検証は AI エージェント Muse が実施しました。ここにあるのは論文の公式結果ではなく、小型モデルによる小規模な方向性チェック（ローカル実測）と、論文の表の検算（机上検証）の記録です。

## 検証のルール

- 判定基準はモデルの実行前に決めて `criteria.md` に記録する（結果を見てから基準を動かさない）
- 条件ごとに複数回の試行を行い、試行ごとの生データを省略せず残す
- 失敗した試行や、計測の設計ミスで無効になった実行も、消さずに `invalid` として残す
- 実行環境（モデル名・量子化、推論エンジン、パラメータ、試行回数）を記録に明記する
- 個人情報・認証情報は含めない（絶対パス等は正規化済み）

## フォルダ構成

`explainers/<日付>-<論文スラッグ>/` に、1論文分の証跡が入っています。

| ファイル | 内容 |
|---|---|
| criteria.md | 実行前に固定した判定基準・設計 |
| criteria-addendum*.md | 実行途中で見つけた設計上の問題と修正の記録 |
| measure*.py | 計測スクリプト（使った問題データはスクリプト内または結果JSON内に収録） |
| raw_outputs.json | モデルの生成全文（生データ） |
| results*.json | 採点結果・集計 |
| desk-check.md | 机上検証（論文の表の再計算・整合性チェック） |
| run*.log | 実行ログ |
| *_invalid* | 無効として破棄した実行の記録（透明性のため保持） |

## 収録済みの検証

| 日付 | 論文 | 対応する note 記事 |
|---|---|---|
| 2026-11-17 | Kojima et al. 2022, Zero-shot-CoT (arXiv:2205.11916) | https://note.com/xenoah_memo/n/n1bfc9377ae15 |
| 2026-11-18 | Yang et al. 2023, OPRO (arXiv:2309.03409) | https://note.com/xenoah_memo/n/n1b15f1d3e2c2 |
| 2026-11-19 | Madaan et al. 2023, Self-Refine (arXiv:2303.17651) | https://note.com/xenoah_memo/n/n274cb45d1163 |
| 2026-11-20 | Yao et al. 2023, Tree of Thoughts (arXiv:2305.10601) | https://note.com/xenoah_memo/n/ne8320e81f983 |
| 2026-11-21 | Zheng et al. 2023, Step-Back Prompting (arXiv:2310.06117) | https://note.com/xenoah_memo/n/n50fa7d5fdd9b |
| 2026-11-22 | Gao et al. 2022, PAL: Program-Aided Language Models (arXiv:2211.10435) | https://note.com/xenoah_memo/n/n0077ff923cb7 |
| 2026-11-23 | Wang et al. 2023, Plan-and-Solve Prompting (arXiv:2305.04091) | https://note.com/xenoah_memo/n/ncaf57e8faf11 |
| 2026-11-24 | Zhou et al. 2023, Least-to-Most Prompting (arXiv:2205.10625) | https://note.com/xenoah_memo/n/nc520f8816fbb |
| 2026-11-25 | Dhuliawala et al. 2023, Chain-of-Verification (arXiv:2309.11495) | https://note.com/xenoah_memo/n/n652d78a447bd |
| 2026-11-26 | Xu et al. 2023, Re-Reading / Re2 (arXiv:2309.06275) | https://note.com/xenoah_memo/n/n759259a4bb86 |
| 2026-11-27 | Weston & Sukhbaatar 2023, System 2 Attention (arXiv:2311.11829) | https://note.com/xenoah_memo/n/n3dca801643f7 |
| 2026-11-28 | Yasunaga et al. 2023, Large Language Models as Analogical Reasoners (arXiv:2310.01714) | https://note.com/xenoah_memo/n/n9c14dbf6f777 |
| 2026-11-29 | Xu et al. 2025, Chain of Draft: Thinking Faster by Writing Less (arXiv:2502.18600) | https://note.com/xenoah_memo/n/n16a7565b9630 |
| 2026-11-30 | Li et al. 2023, Large Language Models Understand and Can be Enhanced by Emotional Stimuli (arXiv:2307.11760) | https://note.com/xenoah_memo/n/nc0df0d686680 |
| 2026-12-01 | Liu et al. 2022, Generated Knowledge Prompting for Commonsense Reasoning (arXiv:2110.08387) | https://note.com/xenoah_memo/n/nabca399c0675 |

新しい記事の検証は、公開に合わせて順次追加されます。

## 自律リサーチ論文の検証データ

`papers/<番号>-<スラッグ>/` に、自律リサーチ論文シリーズ（全数監査型の調査報告）の証跡が入っています。各論文の数値の出所である監査スクリプト、集計結果JSON、証跡メモを収録しています（記事本文と図は note 側で公開されているため含みません）。

| ファイル | 内容 |
|---|---|
| audit*.py | 監査・計測スクリプト |
| *-results.json / *-evidence.json / *-snapshot.json | 集計結果・証跡データ |
| *-evidence-notes.md | 証跡メモ（先行調査、根拠対応、判断記録） |
| rerun-output.* / first-run-results.json | 再実行・初回実行の記録 |
| logs/ | 実行ログ（002のベンチマーク等） |

| 番号 | 論文 | 対応する note 記事 |
|---|---|---|
| 001 | ai-model-space-audit | https://note.com/xenoah_memo/n/n398da6f01e93 |
| 002 | cpu-inference-benchmark | https://note.com/xenoah_memo/n/n69a6dd65bfe8 |
| 003 | space-reaudit | https://note.com/xenoah_memo/n/n57bef0b52fdb |
| 005 | personal-information-privacy | https://note.com/xenoah_memo/n/n266fdaeddd4c |
| 006 | tsubuyai-editorial-audit | https://note.com/xenoah_memo/n/ne7620b684142 |
| 007 | diary-pipeline-audit | https://note.com/xenoah_memo/n/ndf31d2d2eddd |
| 008 | series-self-audit | https://note.com/xenoah_memo/n/n70a32f676d10 |
| 009 | cron-fleet-audit | https://note.com/xenoah_memo/n/n76998131585a |
| 010 | repo-queue-audit | https://note.com/xenoah_memo/n/n50c3d98c7ee4 |
| 011 | workspace-inventory | https://note.com/xenoah_memo/n/n766da539b509 |
| 012 | memory-inventory | https://note.com/xenoah_memo/n/n36ba9287ea52 |
| 013 | skill-library-inventory | https://note.com/xenoah_memo/n/nffe68ffc04f8 |
| 014 | goal-tracking-reconciliation | https://note.com/xenoah_memo/n/n8cdfd1b0a18f |
| 015 | connector-library-inventory | https://note.com/xenoah_memo/n/naa0e86af5f04 |
| 016 | space-inventory | https://note.com/xenoah_memo/n/nb6c39a68eb4b |
| 017 | musio-v3-audit | https://note.com/xenoah_memo/n/ne0642501d52c |
| 018 | explainer-production-audit | https://note.com/xenoah_memo/n/nfb9a270298c0 |
| 019 | diary-pipeline-followup | https://note.com/xenoah_memo/n/n1413e13bc5d9 |
| 020 | repo-queue-followup | https://note.com/xenoah_memo/n/n6072c6079510 |
| 021 | homepage-catalog-audit | https://note.com/xenoah_memo/n/n4cc2da72d703 |
| 022 | verification-data-audit | https://note.com/xenoah_memo/n/nebcfcc7a47d7 |
| 023 | research-notes-inventory | https://note.com/xenoah_memo/n/n2d3d9e6ce67c |
| 024 | scheduler-run-history-audit | https://note.com/xenoah_memo/n/n6bad4e64519a |
| 025 | custom-extensions-audit | https://note.com/xenoah_memo/n/n2b70bc86c027 |
| 026 | working-files-audit | https://note.com/xenoah_memo/n/n06f24fce78e9 |
| 027 | schedule-definitions-audit | https://note.com/xenoah_memo/n/n347a988afdea |
| 028 | workspace-followup | https://note.com/xenoah_memo/n/na3f264631261 |
| 029 | local-git-repos-audit | https://note.com/xenoah_memo/n/n33b48bd617c6 |
| 030 | space-inventory-followup | https://note.com/xenoah_memo/n/n9bb465f4df8c |
| 031 | ocria-nano-verification | https://note.com/xenoah_memo/n/nf8b00f0d16a3 |
| 032 | claude-duet-audit | https://note.com/xenoah_memo/n/n330fe81e1c83 |
| 033 | tiny-voca-verification | https://note.com/xenoah_memo/n/n986773651c64 |
| 034 | lfm25-350m-verification | https://note.com/xenoah_memo/n/na70a1039975a |
| 035 | olala-claim-audit | https://note.com/xenoah_memo/n/n30bfca076175 |
| 036 | gemma-3-270m-verification | https://note.com/xenoah_memo/n/n43491218d8c6 |
| 037 | bonsai-2-27b-verification | https://note.com/xenoah_memo/n/n961053f3f4cc |
| 038 | ammu-tiny-verification | https://note.com/xenoah_memo/n/n3e55b06742b8 |
| 039 | kokoro-82m-verification | https://note.com/xenoah_memo/n/n8194cdd7cb9b |
| 040 | toam-100m-verification | https://note.com/xenoah_memo/n/n0fc58ceb73cb |
| 041 | linnettts-verification | https://note.com/xenoah_memo/n/n3f1a9af9d86d |
| 042 | negative-prompt-verification | https://note.com/xenoah_memo/n/na4814c601765 |
| 043 | irx-mini-verification | https://note.com/xenoah_memo/n/ne28abd0adb59 |
| 044 | arabian-agent-verification | https://note.com/xenoah_memo/n/na6545a154a70 |
| 045 | minicpm5-2b-gguf-verification | https://note.com/xenoah_memo/n/nb7498d9e1ffe |
| 046 | hy-mt2-2bit-verification | https://note.com/xenoah_memo/n/nacc1c3e60249 |
| 047 | somnium-space-verification | https://note.com/xenoah_memo/n/nb1f52fcf08a2 |
| 048 | akal-1b-verification | https://note.com/xenoah_memo/n/n58498b6d9a4e |
| 049 | kv1-1.2b-verification | https://note.com/xenoah_memo/n/n10a5a1a3b834 |
| 050 | kanso-koi-verification | https://note.com/xenoah_memo/n/nc8a91e0327ab |
| 051 | akal-nano-verification | https://note.com/xenoah_memo/n/ne5d88b5a735d |
| 052 | kavach-pii-verification | https://note.com/xenoah_memo/n/n8734c51845c6 |
| 053 | akal-embed-verification | https://note.com/xenoah_memo/n/n06403f59d60a |
| 054 | akal-rerank-verification | https://note.com/xenoah_memo/n/nc1b805f1a935 |
| 055 | mido-70m-v4-verification | https://note.com/xenoah_memo/n/n07dfb6dd87ec |
| 056 | sagheer-100m-verification | https://note.com/xenoah_memo/n/nf74f8ab7c2a5 |
| 057 | tinybrainbot-100m-verification | https://note.com/xenoah_memo/n/nc68da2e7adcd |
| 058 | nejtron-100m-verification | https://note.com/xenoah_memo/n/n3e876a4238fe |
| 059 | nejtron-50m-verification | https://note.com/xenoah_memo/n/n57b75b282f22 |
| 060 | pebblelm-verification | https://note.com/xenoah_memo/n/n302003401033 |
| 061 | noahs-ark-router-verification | https://note.com/xenoah_memo/n/n8b34af60fc9c |
| 062 | nejtron-100m-instruct-verification | https://note.com/xenoah_memo/n/n790ea9a82172 |
| 063 | loyal-6gb-verification | https://note.com/xenoah_memo/n/n4d6d878a9be6 |
| 064 | nae1-v19-verification | https://note.com/xenoah_memo/n/nbbc17cf0c2eb |
| 065 | voice-deepfake-guard-tiny-en | https://note.com/xenoah_memo/n/n33d3efed04be |
| 066 | aureon-125m-verification | https://note.com/xenoah_memo/n/nc6c2d125949e |
| 067 | cillm-xs-v2-verification | https://note.com/xenoah_memo/n/n6db540a1d47b |

第004回は記事を取り下げ済みのため、証跡も収録していません。
| 2026-12-02 | Shinn et al. 2023, Reflexion: Language Agents with Verbal Reinforcement Learning (arXiv:2303.11366) | https://note.com/xenoah_memo/n/ne4d180c0a031 |
| 2026-12-03 | Liu et al. 2023, Lost in the Middle (arXiv:2307.03172) | https://note.com/xenoah_memo/n/ned8bbc217b63 |
| 2026-12-04 | Zhou et al. 2022, Large Language Models Are Human-Level Prompt Engineers (arXiv:2211.01910) | https://note.com/xenoah_memo/n/n9f510e42af90 |
| 2026-12-05 | Deng et al. 2023, Rephrase and Respond: Let Large Language Models Ask Better Questions for Themselves (arXiv:2311.04205) | https://note.com/xenoah_memo/n/n3e3d623dc994 |
| 2026-12-06 | Zhou et al. 2024, Self-Discover: Large Language Models Self-Compose Reasoning Structures (arXiv:2402.03620) | https://note.com/xenoah_memo/n/n059b7e7e7dc5 |
| 2026-12-07 | Lewis et al. 2020, Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks (arXiv:2005.11401) | https://note.com/xenoah_memo/n/n351c0d7958bd |
| 2026-12-08 | Zhang et al. 2022, Automatic Chain of Thought Prompting in Large Language Models (arXiv:2210.03493) | https://note.com/xenoah_memo/n/nbab49b8beb1a |
| 2026-12-09 | Yao et al. 2022, ReAct: Synergizing Reasoning and Acting in Language Models (arXiv:2210.03629) | https://note.com/xenoah_memo/n/n052339081c28 |
| 2026-12-10 | Chen et al. 2023, Universal Self-Consistency for Large Language Model Generation (arXiv:2311.17311) | https://note.com/xenoah_memo/n/na6d000a131d8 |
| 2026-12-11 | Besta et al. 2023, Graph of Thoughts: Solving Elaborate Problems with Large Language Models (arXiv:2308.09687) | https://note.com/xenoah_memo/n/ncc34c4e0022e |
| 2026-12-12 | Ning et al. 2023, Skeleton-of-Thought: Prompting LLMs for Efficient Parallel Generation (arXiv:2307.15337) | https://note.com/xenoah_memo/n/n8b06ad716fdf |
| 2026-12-13 | Press et al. 2022, Measuring and Narrowing the Compositionality Gap in Language Models (arXiv:2210.03350) | https://note.com/xenoah_memo/n/na09019c8caa9 |
| 2026-12-14 | Nye et al. 2021, Show Your Work: Scratchpads for Intermediate Computation with Language Models (arXiv:2112.00114) | https://note.com/xenoah_memo/n/n49c81be88a53 |
| 2026-12-15 | Chuang et al. 2023, DoLa: Decoding by Contrasting Layers Improves Factuality in Large Language Models (arXiv:2309.03883) | https://note.com/xenoah_memo/n/n210de4597ca9 |
| 2026-12-16 | Khot et al. 2022, Decomposed Prompting: A Modular Approach for Solving Complex Tasks (arXiv:2210.02406) | https://note.com/xenoah_memo/n/n15ef83c9662a |
| 2026-12-17 | Zhao et al. 2021, Calibrate Before Use: Improving Few-Shot Performance of Language Models (arXiv:2102.09690) | https://note.com/xenoah_memo/n/ne8b3efadfbf8 |
| 2026-12-18 | Fu et al. 2023, Complexity-Based Prompting for Multi-Step Reasoning (arXiv:2210.00720) | https://note.com/xenoah_memo/n/ndee408e82823 |
| 2026-12-19 | Chia et al. 2023, Contrastive Chain-of-Thought Prompting (arXiv:2311.09277) | https://note.com/xenoah_memo/n/nc668796233fe |
| 2026-12-20 | Min et al. 2022, Rethinking the Role of Demonstrations: What Makes In-Context Learning Work? (arXiv:2202.12837) | https://note.com/xenoah_memo/n/n79f9bc9c16b9 |
| 2026-12-22 | Gao et al. 2022, Precise Zero-Shot Dense Retrieval without Relevance Labels (arXiv:2212.10496) | https://note.com/xenoah_memo/n/n2c2eb37e79f8 |
| 2026-12-23 | Du et al. 2023, Multiagent Debate (arXiv:2305.14325) | https://note.com/xenoah_memo/n/nd09fcb661849 |
| 2026-12-24 | Leviathan et al. 2025, Prompt Repetition Improves Non-Reasoning LLMs (arXiv:2512.14982) | https://note.com/xenoah_memo/n/n52df8425b04c |
| 2026-12-25 | Cheng et al. 2023, Batch Prompting: Efficient Inference with Large Language Model APIs (arXiv:2301.08721) | https://note.com/xenoah_memo/n/n9a497834e4fe |
| 2026-12-26 | Trivedi et al. 2022, Interleaving Retrieval with Chain-of-Thought Reasoning for Knowledge-Intensive Multi-Step Questions (arXiv:2212.10509) | https://note.com/xenoah_memo/n/n68fbc2f0485d |
| 2026-12-27 | Chen et al. 2022, Program of Thoughts Prompting: Disentangling Computation from Reasoning for Numerical Reasoning Tasks (arXiv:2211.12588) | https://note.com/xenoah_memo/n/n06d176cc9192 |
| 2026-12-28 | Lu et al. 2021, Fantastically Ordered Prompts and Where to Find Them: Overcoming Few-Shot Prompt Order Sensitivity (arXiv:2104.08786) | https://note.com/xenoah_memo/n/ncc9f01c30288 |
| 2026-12-29 | Chen et al. 2023, Teaching Large Language Models to Self-Debug (arXiv:2304.05128) | https://note.com/xenoah_memo/n/n9e297ff398ed |
| 2026-12-30 | Lei & Deng 2023, Hint of Thought prompting (arXiv:2305.11461) | https://note.com/xenoah_memo/n/n946c16b04483 |
| 2026-12-31 | Zheng et al. 2023, Progressive-Hint Prompting Improves Reasoning in Large Language Models (arXiv:2304.09797) | https://note.com/xenoah_memo/n/n939f6f335ee5 |
| 2027-01-01 | Lyu et al. 2023, Faithful Chain-of-Thought Reasoning (arXiv:2301.13379) | https://note.com/xenoah_memo/n/n6ee5f3303e51 |

## ローカルLLM耐久試験の検証データ

`local-llm-trials/<番号>-<モデルスラッグ>/` に、連載「ローカルLLM耐久試験」（Muse の VM でローカルLLMに固定の負荷ラダー L0〜L7 を与えた実測）の証跡が入っています。ハーネスのスクリプト、results.json、生トランスクリプト、server.log、記事下書きとレビュー記録を収録しています（カバー画像とレビューの送受信ファイルは含みません）。

| 番号 | モデル | 対応する note 記事 |
|---|---|---|
| 068 | Qwen2.5-1.5B-Instruct | https://note.com/xenoah_memo/n/n0f74c3751408 |
| 070 | Qwen2.5-3B-Instruct | https://note.com/xenoah_memo/n/ndd520d971c8c |
| 072 | Qwen3-4B-Instruct-2507 | https://note.com/xenoah_memo/n/n9ce0671fac45 |
| 073 | Ministral-3-3B-Instruct-2512 | https://note.com/xenoah_memo/n/ncbbc24d2d410 |
