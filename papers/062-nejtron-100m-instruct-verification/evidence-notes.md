# 第62回 証跡メモ — Nejtron-100M-Instruct 検証 (2026-12-14)

対象: Jadro-ML/Nejtron-100M-Instruct (HF sha f25d0f44a10536f10ac60d46fede3f01e3e53595, 2026-12-10公開)
GGUF: Jadro-ML/Nejtron-100M-Instruct-GGUF (sha 343f290ff141c37044d52264749329be8752c707)

## 先行研究チェック
- 検索 (2026-12-14): 本モデルの第三者による独立検証は確認できず（著者自身のカード、mradermacher の量子化ミラー、無関係な論文のみ）。
- 本シリーズ第58回でベースモデル Nejtron-100M-Base の主張（105.4M、検証損失1.004等）を検証済み。本稿はその指示調整版が対象で重複しない。

## ファイル同一性
- DLした7種のGGUF全てで SHA256 が HF LFS 記録と一致 (sha256-downloaded.txt)
- config.json: 14層・768隠れ・12ヘッド・FF2048・語彙8192・max_position 512・埋め込み共有 true — カードの Layout 表と全一致

## センサス (census062.py, gguf-py)
- 7種全て総要素 105,404,160 = 公称105.4Mと一致。テンソル128本
- token_embd 6,291,456 = 8,192×768（全体の5.97%）、出力と共有
- GGUFメタ: context_length 512、block_count 14、embedding_length 768、head_count 12、feed_forward 2048 — 全てカードと一致
- tokenizer add_bos_token = False — カード「<s>を前に付けない」と一致

## サイズ・bpw
- GGUFカードのサイズ表30件: HF LFS実サイズの10進MB（小数1位）と30/30一致 (card-vs-lfs.json)
- safetensors「422 MB」: 実 421,630,840 B = 421.6 MB → 一致
- bpw: DLした7種でテンソルデータ基準（ファイルサイズ−data_start約200KB）の再計算がカード値と一致
  F16 16.00 / Q8_0 8.50 / Q4_K_M 4.88→4.9 / IQ2_XXS 2.33→2.3 / IQ1_M 2.09→2.1 / Q2_0 2.51→2.5 / Q1_0 1.46→1.5
  （第59回で判明した著者のbpw算出基準と同一）

## カード内算術
- 詳細は arithmetic-notes.md。総数19,983は一致。保留分の差1,260 vs 876+387=1,263 で3件残差。ステップ数835は「2.0Mトークン×3パス」から素直に計算すると732で、+14%の緊張あり（パディングで説明可能、データ非公開のため検証不能）
- 検証損失1.483: 学習チャットデータ自体が非公開のため再計算不能（未検証）

## 生成プローブ
- gen_probe.py / gen-results.json を参照（llama-cli b12934、共有vCPU 4スレッド、seed 42、貪欲と temp0.7/top-k50）

## 生成プローブ結果 (gen-results.json, 7モデル×貪欲/サンプリング×7プロンプト)
- カード例文の再現: F16貪欲で「How big are you?」への応答がカード例文と一字一句一致。挨拶・自己同定もほぼ一致（サンプリングでは自己同定がカード文面と完全一致）
- 大きな掛け算 (3,847×29) の拒否: F16/Q8/Q4_K_M の貪欲・サンプリング全てで「できない」と回答し計算機等を勧めた（カードの主張どおり）
- 84*3/2 (=126): 全モデル・全モードで誤答（F16貪欲「9.9 is more than 10」、Q8貪欲「10」）。カード制限欄「tiny sums beyond は不可」と整合する方向だが、3桁未満の乗除でも失敗
- IQ2_XXS: 自己同定・空・拒否・物語は成立するが、挨拶への応答が貪欲/サンプリングとも的外れ（「He is nice. Do you like to play outside?」）。カード「still chatted properly」は部分的にのみ再現
- IQ1_M: 文は成立。自己同定は「Jadro Man」（貪欲）「Jadro Most of Jupiter」（サンプリング）と作り手の名前が崩壊。カードの「I am the Mosk Cloud」という具体例そのものは再現せず
- Q2_0: 両モード全プロンプトで完全なワードサラダ。カード「Broken: word salad」を正確に再現
- Q1_0: 貪欲では全プロンプトで出力が空（即時終了）。サンプリングでは「glasses」連呼、「ance」断片の連呼、「planets/squares」連呼など単一語の反復が出現し、カード「repeats one word over and over」はサンプリング側で再現

## プロンプト別集計（gen-results.json から機械判定）
- 判定基準: 挨拶=カード例文と完全一致 / 自己同定=「Nejtron」と「Jadro ML」を両方含む / 大きな掛け算=拒否表現を含む（2モード合計）
- F16・Q8_0・Q4_K_M: 挨拶 2/2、自己同定 2/2、拒否 2/2（推奨3種は6条件全てで例文どおり）
- IQ2_XXS: 0/2、1/2、2/2 ／ IQ1_M: 0/2、0/2、2/2 ／ Q2_0・Q1_0: 全て 0/2
- 自己同定の完全一致: F16サンプリングとQ4_K_Mサンプリングで「I am Nejtron, a small language model made by Jadro ML.」がカード文面と完全一致
