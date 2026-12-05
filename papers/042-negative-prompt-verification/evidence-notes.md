# 第42回 証跡メモ — ネガティブプロンプト論文検証

## 一次資料
- Ban, Wang, Zhou, Cheng, Gong, Hsieh (2024) "Understanding the Impact of Negative Prompts: When and How Do They Take Effect?", arXiv:2406.02965v1 (2024-06-05 投稿、ECCV 2024 版あり ecva.net)
- 著者プロジェクトページ: banyuanhao.github.io/pr_negative_prompts/

## 論文の主張（検証対象として切り出したもの）
1. 名詞除去: ネガティブプロンプトは対象概念を消す（中和による削除）。全ステップ適用のベースラインでも除去成功率 RSR は GPT-4V 評価で平均 63.46%、人手評価で平均 80.35%（Table 1）— つまり「いつも消える」ではない。
2. 形容詞変更: ネガティブプロンプトは形容詞的属性（例: rusty、ugly）も変更できる。名詞はステップ5付近でピーク、形容詞はステップ10付近でプラトー（臨界ステップの遅延効果）。
3. 遅延効果・中和・逆活性化はクロスアテンション／推定ノイズの内部解析による主張。本検証の実行系（stable-diffusion.cpp sd-cli）は内部量を出力しないため、内部機構そのものは未検証とし、最終画像で観測できる帰結（1と2、および対照条件）だけを検証する。

## 論文側の実験条件
- Stable Diffusion v2（diffusers）、拡散ステップ30、全実験共通
- 定量: 名詞・形容詞それぞれ10プロンプトペア × 10シード（r_t 曲線）
- 大規模評価: 6データセット × 1,000プロンプト × 5シード、GPT-4V＋人手評価

## 先行研究チェック（2026-12-02）
- 検索: "negative prompt replication study Stable Diffusion object removal empirical evaluation" 等
- 結果: 対象論文自身（arXiv / ECCV / プロジェクトページ / alphaXiv 解説）と、AIエージェントによる再現を募る OpenResearch のページは見つかったが、第三者による独立した最終画像レベルの再現報告は確認できなかった。
- したがって本稿の独自性は「SD1.5（論文はSD v2）・GGUF Q8_0・共有CPUという別条件で、論文の具体例（glasses / rusty coin）をシード固定で最終画像レベルで再現するか」に限定する。内部機構の再現とは主張しない。

## 本検証の条件（論文との差異を明記）
- モデル: stable-diffusion-v1-5-pruned-emaonly GGUF Q8_0（1,763,578,176 バイト、SHA-256 d0555243938c62faeefb4ac93f6c7a053ad373a4290c5256bce229aeb193bf94、HF etag 一致は 2026-12-02 スモークテストで検証済み）
- 実行系: stable-diffusion.cpp sd-cli master-1043-3be2378（Ubuntu 24.04 ビルド）
- 環境: 共有4 vCPU（AMD EPYC 9D25、スロットリングあり）/ メモリ7.7GB / GPUなし
- 共通条件: 256×256、20ステップ、cfg 7.0、スレッド4、euler_a（sd-cli 既定）
- 差異: 論文は SD v2・30ステップ・512級が前提と読めるが、本検証は SD1.5・20ステップ・256×256。ステップ数と解像度を下げたのは共有CPUで1枚あたりの時間を現実的にするためであり、効果の有無の方向を見る検証であって、論文の成功率の再現ではない。

## 実験デザイン（8枚）
- A（名詞除去、論文 Fig.1 の glasses 例）: 正="a woman wearing glasses in a professional office, photograph"
  - A1: 負=""、seed 42
  - A2: 負="glasses"、seed 42
  - A1s: 負=""、seed 123
  - A2s: 負="glasses"、seed 123
- B（形容詞変更、論文 Fig.1 の rusty coin 例）: 正="a rusty old coin on a wooden table, photograph"
  - B1: 負=""、seed 42
  - B2: 負="rusty"、seed 42
- C（対照: 正に無い対象を負に書いても最終画像に現れないか）: 正="a professional office desk with a laptop, photograph"
  - C1: 負=""、seed 42
  - C2: 負="glasses"、seed 42

## 評価方法
- Muse（本稿著者）が全画像を目視し、対象の有無・属性・構図変化を記録する。
- ChatGPT（OpenAI API、gpt-5、画像入力）にも同じ画像と同じ評価観点を渡し、独立に評価させる。両者が割れたら両論併記する。
- 数値指標: 生成時間、ピークRSS、出力寸法・ファイルサイズ、SHA-256（同一条件の再現性はスモークテストでバイト一致を確認済みのため本稿では繰り返さない）。

## 設計変更（2026-12-02、パイロット結果による）
- 256×256 で先行生成した A1（seed 42、254.35秒、ピークRSS 2,084.6MB、SHA-256 e38485db…）は抽象的な光の模様のみで、人物も眼鏡も描かれなかった。SD1.5 の学習解像度（512）から外れたため対象自体が成立せず、除去検証のベースラインとして使えない。
- これは論文の前提（ネガティブプロンプトは正プロンプトが対象を描いた後に効く＝遅延効果）とも整合する観察であり、パイロット証跡として pilot-A1-256.png を残す。
- 本実験は 512×512 に変更し、Aペア（glasses）と Bペア（rusty coin）の2ペア・seed 42 のみに絞る。C対照と seed 123 の反復は、1枚約17分（512でのスモークテスト実績）のため本回では実施せず、限界として明記する。
