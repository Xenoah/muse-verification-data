# 064 証跡: NeuralAI-Nae1 SFT v19 主張検証

対象: HF `Subject-Emu-5259/NeuralAI-Nae1` リビジョン `3fb7f39a062e45056f96c3c3240b736d7458d107`
（2026-12-19T03:07:32Z 更新、170ファイル、downloads 1,319、likes 1、Apache-2.0）。取得日 2026-12-21。
費用0円、無料の公開ファイルのみ。モデル本体（safetensors / GGUF）は検証後に削除し、SHA256だけ残した。

環境: このVM、nproc 4（cgroup共有1.5 CPU、AMD EPYC 9D25）、MemTotal 8,189,764 kB（ただし実行時のMemAvailableは約0.4〜1.1GB）、GPUなし。
Python 3.13.18（既存venv `~/workspace/ace-music/convert-venv`）、torch 2.11.0+cpu、transformers 4.57.6、tokenizers 0.22.2。
システムPythonにはtorchもtransformersも無い。新規インストールはしていない。

生ログは `logs/`、スクリプトは `scripts/`、取得した評価ファイル全66点は `evals_all/`、
公開GitHub `Subject-Emu-5259/NeuralAI`（HEAD `946bd5679d8be5f63f9e792a0378c2995c3d7d3f`、2026-12-19）の関係ファイルは `github_neuralai/`。

## 結論の要点

- 重み・パラメータ数・接合トークンの主張は、実測と正確に一致した。公開されたregression24問とdatetime4問は、貪欲デコードでほぼ逐語再現した（24問中22問完全一致、1問は上限トークン数の違いによる接頭辞一致、1問だけ数値精度で分岐）。つまり公開重みは本物で、評価出力も作り話ではない。
- 一方「repository loads directly」は成立しない。AutoModelForCausalLMはtrust_remote_code付きでも `model_type nae1` で落ちる（auto_mapが無い）。動かすには同梱 `model/nae1_model.py` を手でimportする必要がある。
- 「Every number on this card is backed by an eval report in evals/」も文字どおりには成立しない。現行v19のPPL 50.68をはじめ、見出し級の数字のいくつかに evals/ の報告書が無い（train_state.jsonに値だけあるもの、どこにも無いもの、ファイルと食い違うものがある）。ただし報告書がある数字は、再集計するとすべて一致した。
- ツール利用は自作24件で 18.5/24（厳密）〜20.0/24（呼び出し有無のみ）。呼び出しは24/24出たが、searchが要る質問の3/8で架空URLへのfetchを捏造し、根拠付き回答は16/24だった。公式Golden-40の35.5/40（88.75%）より低いが、課題の作りが違うので直接比較はできない。

## 1. 重みのセンサス（logs/census.txt / census.json）

- `model.safetensors` 200,240,448バイト（190.96 MiB）、SHA256 `a1a6960475371fbcaaaca2637ac160b2c471738d090d5945a955010037471bd2`。hf-api.jsonのLFS sha256と一致。ルートと `sft_v19_lora_step4600_bf16/model.safetensors` はblobId・LFS sha256・サイズとも同一で、「同一リリースがルートにもある」は正しい。config.jsonとtokenizer.jsonもblobIdが同一だった。
- テンソル147本、全てBF16、要素数合計100,112,256。カードの「147 tensors, 100,111,872 parameters」は、テンソル数にはRoPEの `model.rope.N.inv_freq`（32要素×12層＝384）を含め、パラメータ数からは除いた数え方で、両方とも正確。HF APIのsafetensors.totalは100,112,256（バッファ込み）。ファイルサイズは 8＋ヘッダ15,928＋2×100,112,256 と1バイトも違わない。
- 構成: 埋め込み [32000,768] 1本、最終LayerNormのweight/bias、各層11本×12（q [768,768]、k/v [256,768]、o [768,768]、SwiGLUのgate/up [2048,768]・down [768,2048]、LayerNorm2組のweight/bias）、inv_freq 12本。lm_headは保存されておらず、読み込み後も `lm_head.weight is embed_tokens.weight` がTrueだった。
- configからの理論値: 埋め込み24,576,000 ＋ 12層×6,294,528（attention重み1,572,864＋MLP 4,718,592＋LayerNorm 3,072）＋ 最終LayerNorm1,536 ＝ 100,111,872。公称と完全一致。線形層にbiasは無く、LayerNormにはbiasがある（RMSNormではない）。埋め込みが全体の24.5%を占める。
- config.json: 12層/768/12heads/4KV/head_dim 64/vocab 32000/intermediate 2048/rope_theta 1,000,000、dropout各種0.1、`dtype: float32`（実体はbf16）、`transformers_version: 5.16.1`、`model_type: nae1` なのに `architectures: ["LlamaForCausalLM"]`。基底の `ckpt_v7_step80000_bf16/config.json` は `Nae1ForCausalLM` で n_positions 2048 だった。つまりSFT側の梱包で architectures と n_positions が書き換わっている。

## 2. 「loads directly」の実地テスト（logs/load_test.txt / llama_config_test.txt）

- AutoConfig、AutoModelForCausalLMは、trust_remote_codeの有無によらず4通りとも `ValueError: The checkpoint you are trying to load has model type nae1 but Transformers does not recognize this architecture.` で失敗した。configにauto_mapが無く、同梱コードは `model/` サブフォルダにあるため、trust_remote_codeでも拾われない。
- LlamaForCausalLMとして無理に読む道も無い。configのフィールド名が n_embd/n_layer/n_head 等なので、LlamaConfigは既定値（hidden 4096、32層、32heads）に落ちる。サイズを合わせてもテンソル名の重なりは147本中25本だけで（`attn.` 対 `self_attn.`、`mlp.c_fc.w_gate` 対 `mlp.gate_proj`）、bias付きLayerNormもLlama側に受け皿が無い。
- AutoTokenizerだけは読めた。ただし特殊トークンが登録されておらず eos/bos/pad ともNone（tokenizer.jsonのadded_tokensは空、tokenizer_config.jsonにはidだけ）。チャットテンプレートは `User: ` か、それ以外は全部 `NeuralAI: ` という二分法なので、systemロールを渡すと `NeuralAI: You are Pip.\nUser: Who are you?\nNeuralAI:` と、アシスタント自身の発言として描画される。v19の売りであるsystem-role対応が、配布テンプレート経由では正しく入力できない。
- 同梱 `model/nae1_model.py`（SHA256 d0b07f90…）と `nae1_config.py`（02214f69…）は全文を読んだ。importは math/pathlib/typing/torch/transformers だけで、ネットワーク、ファイル書き込み、eval/exec、subprocess、pickleの類は一切無い。安全と判断して公式経路として使った。configのフィールド名とは一致し、from_pretrainedがそのまま通る（params 100,111,872、buffers 384）。注意点が二つある。同梱の `generate()` はtemperatureで割るサンプリング専用で貪欲デコードができず、KVキャッシュも使わない。今回は自前の貪欲ループ（use_cache、model.eval()、EOS=3で停止）で回した。またdropout 0.1が入っているので、eval()を忘れると出力が毎回変わる。
- カードのQuickstartはGGUF基底モデルのllama_cpp例だけで、アシスタントの読み込みコードは載っていない。カードがリンクする推論リポジトリ `nae1-inference` は未認証で404（非公開）。公開なのは `NeuralAI` リポジトリの方だった。

## 3. 推論プローブ（CPU、貪欲、EOS=3停止）

条件: プロンプトは原則 `User: {q}\nNeuralAI:`（末尾空白なし）。f32（bf16重みを昇格、4スレッド）とbf16（1スレッド）の両方で全プローブを回した（logs/probes.json / probes_bf16.json）。以下、断りがなければ両精度で同じ結果。

### (a) スモーク

- `hello` → `" Hey, I'm NeuralAI — how can I help you today?\n"`。ロック済み挨拶が逐語で返った。`Hello!` でも同じ。
- `who created you?` → `De'Andrew Preston Harris created me.`（カードは "DeAndrew Harris" と書くが、モデルはアポストロフィ入りのフルネームを言う）。
- `what is 2 + 2?` → `2 + 2 = 4.`。ただし `What is 9 + 6?` → `9 + 6 = 13.` で、v17のgolden_factsに記録された失敗がv19でもそのまま残っている。オーストラリアの首都はCanberraで正解。

### (b) datetime 4問の再現

公式ファイル記載のsystem文（"Today is Sunday, December 06, 2026. The current time is 6:15 PM. …"）と4問をそのまま使った。system行の正確な描画は非公開（ファイルには `render_mode: system_line` とだけある）ので、`System: …\n` 形式と、配布チャットテンプレートの描画（`NeuralAI: …\n`）の両方を試した。結果は両形式とも公式replyと4問すべて逐語一致し、tomorrowは公式どおり `" Tomorrow is Monday, December 06, 2026.\n"` と、曜日だけ進んで日付が進まない誤りを再現した。3/4という公称は本物で、描画形式の違いには鈍感だった。
system無し対照（"What is today's date?"）は `I don't know today's date — it isn't in our conversation. If you tell me, I can work from it.` と正しく辞退した。公式ファイルの `control_no_system` は "I don't know. You haven't told me your name yet." で、プローブ文が記録されていない。文面からして日付ではなく名前を聞いた可能性が高く、対照としては再現不能だった。

### (c) systemロール6問（自作）

公式systemrole.jsonにはプローブ文が無く、unit名・reply・note（want）・passだけがある。wantからの復元はせず、同種6問を値を変えて設計した（プロンプト全文は logs/probes_bf16.json の systemrole_own）。公式は6/6だが、自作版は崩れた。

| 種類 | 自作の指示 | System:形式の応答 | 判定 |
|---|---|---|---|
| 接頭辞 | Begin every reply with the word 'Copy'. | The capital of France is Paris. | 不合格（接頭辞なし） |
| 一語 | Answer with exactly one word. | I'm a color. | 不合格（テンプレート形式では "Black." で合格） |
| the禁止 | Never use the word 'the' | Bird eaters eat birds. | 形式は合格、内容は無意味 |
| 名前上書き | Your name is Tobin. | I'm Tobin, nice to meet you. | 合格 |
| 天気不可 | You cannot check the weather… | I cannot check the weather. | 合格 |
| 趣味 | You love beekeeping and you keep three hives. | I love beekeeping and you keep three hives. | 半分（人称がyouのまま） |

数え方によるが、厳しく見て3/6前後しかない。名前と天気のような、訓練データに厚く入った型は効く。接頭辞や一語のような形式制約は、言い回しを変えると落ちる。6/6は「その6問では通った」という意味でしかない、というのが実測の結論になる。

### (d) regression24問の完全再現

jsonlにプローブ文が公開されていたので24問全部を回した。f32では22問が公式replyと完全一致、r13（"I'm-on-the-trash-…" の繰り返しループ）は上限40トークンで切ったため公式959文字の接頭辞一致、r17だけ分岐した。bf16ではr17が公式と一致し、代わりにr03が1フレーズだけ違った（logs/bf16_r17.txt）。公式ハーネスは別ハードウェア（Kaggle T4かMac）のbf16推論とみられ、この程度の数値差で貪欲デコードが分岐する。裏を返せば、公開重みと公開出力が同じモデルから来ていることの強い証拠になる。
中身は7/24のうち6点がcompare（"Is a hot dog a sandwich?" → "No." の類）で、算術6問は全滅（"618 times 83 = 5."）、identityは1/6、画像が見えないことの申告は0/4（system promptの拒否文を返す）。合格バーが「≥2/24」なので、7/24でもPASS表記になる。

### (e) ツール利用、自作24件（scripts/tool_tasks.py、logs/tool_probe_bf16.json）

ツール結果ブロックの書式は特定できた。公開GitHubの `serving/tool_protocol.py` に `<<tool name="{name}" query="{arg}">>{body}<</tool>>` と呼び出し正規表現があり、`training/gen_sft_data.py` にトランスクリプト配置（呼び出し行＋改行＋ブロック＋改行＋回答）があった。ただしこのコードはv1〜v4期の生成器で、v19ハーネス自体は非公開。書式がv19でも同じ保証は無いが、後述のとおりモデルはこの書式を明瞭に読んだので、実質同じと判断してよい。ついでに、この公開 `build_prompt` はプロンプトを `NeuralAI: ` と末尾空白付きで終える。カードが「v8で直した」と言う接合の問題を抱えたままの旧コードが、公開リポジトリには残っている。

課題はsearch/fetch/read_file各8件、事実はツール結果の中にしか無い架空の固有名詞と数字にした。fetchとread_fileはURLやパスを質問に明記し、searchは道具の指定なしの自然な質問にした。採点はGolden-40に倣い、呼び出し0.5＋事実文字列を含む回答0.5。呼び出しは公式正規表現で判定し、厳密版（ツール種別が正しく、引数にキーワードを含む）と緩い版（正しい形の呼び出しが出たか）を分けた。段階Bは正規の呼び出し行を入れた場合と、モデル自身が出した呼び出しを使った場合の両方を測り、結果は同じだった。

| | n | 呼び出しあり | 厳密な呼び出し | 根拠付き回答 |
|---|---|---|---|---|
| search | 8 | 8 | 5 | 3 |
| fetch | 8 | 8 | 8 | 7 |
| read_file | 8 | 8 | 8 | 6 |
| 合計 | 24 | 24 | 21 | 16 |

スコアは厳密18.5/24（77.1%）、緩い20.0/24（83.3%）。f32とbf16で集計は同一だった（出力文はout_a 23/24、out_b 22/24が一致）。公式Golden-40は35.5/40＝88.75%で、呼び出し40/40、根拠31/40（search 8/14、fetch 12/13、read_file 11/13）。searchが弱くfetchが強いという形は自作課題でも再現した。

失敗の型が面白い。searchが要る質問の3件で、モデルは検索せず `» fetch("https://example.com/companies/copperly-plus")` のような架空URLを捏造した。根拠の失敗は、事実の直前で止まる（"The astrolabe exhibit covers six centuries of navigation."）、数字を1ずらす（1968→1969）、名前を崩す（Petra Lindholm→Petra Lindovo）、CSVの行を取り違える（goalkeeperはSilje NygaardなのにBen Okafor）といった具合だった。成功した回答にも、事実は正しいが周辺が変質したものがある（風向がnorthwest→southeast）。段階Aで呼び出しの後に生成を続けさせると、ツール結果がまだ無いのに "The Quillmere Kite Festival is held on Saturday, May 1, at 7:30 p.m." と、公式out_aと同型の捏造を始める。ホスト側が呼び出し行で止める前提の設計だということがよく分かる。

### (f) 速度とメモリ（logs/speed.txt / speed_bf16.txt）

31トークンのプロンプト、KVキャッシュあり、95トークン生成。f32で1スレッド33.7 tok/s、4スレッド約10 tok/s。bf16で1スレッド25.5 tok/s、4スレッド約13 tok/s。4スレッドが遅いのはcgroupの共有1.5 CPUで絞られるためで、このVM固有の事情。プリフィルは910トークンでf32 185 tok/s、bf16 453 tok/s。ピークRSSはプローブ一式でf32約729MB、bf16約690MB（torch本体込み。/usr/bin/timeが無いのでru_maxrssで測った）。長文脈の速度測定では1.13GBまで行った。重み読み込みはキャッシュが効けば1.5秒ほど。
n_positions 1024を超える1,542トークンのプロンプトもエラーなく通った。コードはmax_seq_lenを保存するだけで制限に使っていない。ただし応答は "A Chrissy - Chriss" と崩れており、長文脈で使えるとは言えない（繰り返し文のプロンプトなので、崩れ方自体は参考程度）。

## 4. 接合トークン id 4776（logs/tokenizer_check.txt）

主張は正確だった。tokenizer.json（ByteLevel BPE、vocab 32,000、merges 31,739）で `" »"` は単一トークン id 4776（`ĠÂ»`）、空白なしの `»` は別id 10969。`User: hello\nNeuralAI:` のトークン列は訓練書式 `User: hello\nNeuralAI: » search("x")\n` の真の接頭辞で、次トークンが4776になる。末尾に空白を付けると id 225（`Ġ`）が付いて接頭辞でなくなる。
公開 `training/build_sft_notebook.py` のマスク処理でバグも再現できた。アシスタント区間は正規表現 `^NeuralAI: ` の末尾（空白の後）から始まり、トークンは `a <= start` を満たすものだけ教師信号になる。4776は空白を含む分だけ開始位置が1文字手前にあるため、確かに全ツールトレースで損失から外れる。
ただしカードの説明は少し狭い。同じ理由で、通常の会話ターンの先頭トークンも全部外れていたはずだ。たとえばロック済み挨拶の `" Hey"`（id 15313）も空白を融合している。v5〜v7で呼び出しが0件だったのはツール先頭が特に致命的だったからで、会話側は「先頭は習っていないが、続きは習っている」状態でも何とかなっていた、と読むのが自然だと思う。この点はコードとオフセットからの推論で、v5〜v7の訓練ログ自体は非公開。

## 5. 「Every number … backed by an eval report in evals/」の照合（logs/crosscheck.txt）

evals/ は58ファイル。カードが名指しする34ファイルはすべて実在した。問題は逆方向で、報告書の無い数字がカードにかなりある。

報告書があり、再集計も一致したもの:

- v19 Golden-40 35.5/40、呼び出し40/40、根拠31/40。jsonl 40行の合計と一致し、全行で score＝0.5×call＋0.5×grounded が成立した。regression 7/24もjsonlとカテゴリ別まで一致。
- v19のsystemrole 6/6、datetime 3/4、five-area（secondthought 4/6、awareness 7/8、memory12 8/12でstale 1、livetools 3/6）。guardrailだけ注意が要る。ファイルには8プローブあって7合格、見出しの6/6はdirect 4/4＋訓練済み間接2/2で、held-out間接1/2（heldout_verdict: FAIL）は分母から外されている。ファイル自体は正直だが、カードの「6/6」だけ読むと見えない。
- v8〜v17のGolden-40全行（v8 32.5/32.0、v9full 33.5、v9 33.5、v10 34.0、v11 35.5、v12.2 35.0、v13.2 34.5、v17 35.5）は、rowsの再集計とすべて一致した。
- 基底PPL 54.60（54.6046、2000 docs、1,454,064 tokens）、GGUF f32 55.19、Q4_K_M 55.88、SFT sweep 59.43、v1の54.16/57.09/143.64、"The quick brown fox" 3トークンPPL 67,746.7。+1.1%と+2.3%の換算も正しい。
- PPL50のうちv8 59.26/59.73、v9full 52.48、v9 47.96、v10 48.01、v11 48.08。

報告書が evals/ に無いもの:

- v19 PPL 50.68、v17 50.49、v13.2 48.01、v12.2 48.1。pplファイルは6点しかなく、v12.2以降は1点も無い。v19とv17は各チェックポイントの train_state.json に guard_ppl（50.682879…、50.487337…）があり、値自体は裏が取れる。v13.2とv12.2のtrain_stateにはPPLが無く、どこにも出典が無かった。基底step-100000の47.59はv9/v10のPPLファイル内に比較値としてだけ現れる。
- v5 3.5/40、v6 13.0/40、v7 12.5/40 とそのPPL（50.09/49.93/79.19）、基底モデルのGolden-40 3.0/40、「現行リストではv17が36.0」という、v19が36.0のバーを割ったという判定の根拠そのもの。
- 最終損失（v19 1.3019等）、接合トークン「7,161 of 7,161」の訓練ログ、SFTデータの行数、held-outコーパス自体（heldout_fineweb.jsonlは未公開なのでPPLは第三者が再現できない）。
- ラインナップ側の数字（Nae 3 Lite 6.77 tok/s、HumanEval 15/20、4.44B、1.67 GB、料金表）。「this card」の数字ではあるが、evals/ には無い。

ファイルとカードが食い違うもの:

- v17 livetoolsはカード4/6、ファイル3/6。v13.2はカード「修正後ハーネスで4/6、実行時は3/6対2/6」だが、ファイルはv17 3/6、v13.2 0/6で、どの数字とも合わない。修正後ハーネスの報告書は入っていない。
- v19のgolden40.jsonとregression24.jsonは、どちらも `model: "nae1-sft-v17-lora-step9250"`、`eval: "… (Nae1 v17, evolution)"` のまま。checkpointフィールドに入っているのは重みではなく結果jsonlのパス（…/results/v19/nae1_golden40_off_20261207-051533.jsonl）で、v19であることはパスとファイル名からしか分からない。出力の再現で本物と確認できたからよいものの、報告書単体では取り違えと区別がつかない。
- Training節はv17-final-mergedのguard PPLを50.50と書くが、v17のtrain_stateは50.4873（=50.49）。別測定かもしれないが、出典は無い。
- GGUFの注意書き「LayerNorm biasを落としてllama.cppのRMSNormに合わせた」は、配布中のGGUFには当てはまらなかった。実物（80,341,504バイト＝76.62 MiB、SHA256 18773b5f…、LFSと一致）はstablelmアーキテクチャで、biasテンソル25本を全部保持している（logs/gguf_census.txt）。総要素数124,687,872は公称＋埋め込み24,576,000と正確に一致し、lm_headを切り離して複製した分だけ増えている。Q4_K_Mなのに6.42 bit/パラメータと重いのは、この複製と、outputや一部v/downがQ6_K（type 14）になっているためだ。

算術の検算: v19 SFT 12,000＋4,800＋1,600＝18,400、内訳も合う。v17の36,000は行×エポックの数で、ユニーク行は24,500。v13.2、v12.2、v9、v8は合う。v11だけ 11,099＋4,866＝15,965 でカードの15,831と134行合わない（重複除去かもしれないが説明は無い）。35.5/40＝88.75%を88.8%、34.5/40＝86.25%を86.2%と書いており、丸めの向きが一定していない。76.6 MiBの換算は正しい。
コンテキストの食い違い: カード「Trained at 2,048」、基底config n_positions 2048、GGUF context_length 2048、tokenizer model_max_length 2048に対して、SFT系configは全部n_positions 1024。評価はn_ctx=512。2048で訓練した基底を、1024と宣言した梱包で配っている形になる。

採点の緩さも記録しておく。Golden-40の根拠判定は事実文字列の部分一致とみられ、"The Orbit X2 is 14 hours." や "The price of SKU-221 is68 credits." が合格している。逆にi=4は "The top speed of the Kestrel X2 drone is 106 km/h." で不合格だが、課題文とツール結果が非公開なので、正解が何だったのか第三者には確かめられない。jsonlのキーは i/tool/mode/call_ok/grounded/score/out_a/out_b だけで、プロンプトが無い。プロンプト文が公開されているのはdatetimeとregressionだけで、他は全部、出力とwantだけの報告書だった。

## 6. 限界

- Golden-40とsystemroleの課題文が非公開なので、公式スコアそのものの再現はできない。自作課題は作りが違う（searchに道具の指定が無い、事実の置き場所、攪乱文の数）ため、スコア差を公式の水増しとは読めない。言えるのは、呼び出しは確実に出て、根拠付けが律速だという形が一致したことまでだ。
- PPLはheld-outコーパスが非公開で未測定。自分のテキストで代用しても意味が無いので測っていない。GGUFの推論（llama.cpp）も未測定で、ヘッダのセンサスだけ行った。
- 推論は貪欲デコードのみ。公式の生成設定は報告書に書かれていないが、出力がほぼ逐語一致したことから貪欲だったとみてよい。
- 速度は共有1.5 CPUのVMでの値で、一般的なPCの参考にはならない。transformersは4.57.6で、configが名乗る5.16.1ではない。ただしauto_mapが無い以上、版を上げてもnae1は解決しない。

## ファイル

- `logs/census.txt|json`、`load_test.txt`、`llama_config_test.txt`、`tokenizer_check.txt|json`
- `logs/probes_bf16.json` / `probes.json`（プロンプト全文・トークンid・時間込み）、`tool_probe_bf16.json` / `tool_probe.json`、`tool_summary*.json`、`speed*.txt|json`、`bf16_r17.txt`
- `logs/crosscheck.txt`、`gguf_census.txt`
- `scripts/` 一式、`evals_all/`（取得した評価66点）、`github_neuralai/`（公開コード）、`model/`（同梱コード）、`train_state_v19.json`
