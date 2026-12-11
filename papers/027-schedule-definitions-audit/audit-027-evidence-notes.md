# 論文027 証跡メモ: スケジュール定義ファイル全数棚卸し（2026-11-24）

## 権威スナップショット（親エージェント取得、本監査の照合相手）
- 取得方法: cron.list（include_disabled=true）、2026-11-24 約05:46 JST
- 総数51件、有効50件、無効1件（muse-use-cases-report-20261106、過去のrunonce）
- システムジョブ: feed-pulse-00〜23 の24件（各時ちょうどのdaily）、deterministic-doctor（interval 1h）、profile-image（interval 168h）
- heartbeat: interval 30m、mode heartbeat、owner null、1件
- 非システムの利用者ジョブには本シリーズの準備・公開×4などが含まれる

## 先行研究チェック（2026-11-24実施、2クエリ）
- 日本語クエリ: 「cron スケジュール定義 棚卸し 監査 ジョブ一覧 管理」
- 英語クエリ: 「cron job inventory audit scheduler definition sprawl management」
- 結論: cronジョブの一覧化・棚卸し・監査の一般手法（crontab、/etc/cron.d、スプールの確認、cron sprawl対策としての棚卸し表の作成など）は広く存在する。したがって本稿の独自性は手法ではなく、本エージェント自身のスケジュール定義の全数実データ（定義ファイル45件の実測と、実行系スナップショット51件との突合結果）に限定する。なお本シリーズ第24回は実行「記録」の監査であり、本稿は定義そのものが対象で、対象が異なる。

## ディスク監査の方法
- スクリプト: audit027.py（本フォルダ）
- 走査対象: ~/workspace/cron.d/**、~/workspace/system-cron.d/**、~/workspace/goals/*/crons/** の *.md 全件（読み取りのみ）
- system-cron.d はディスク上に存在しなかった（exists=false）。隠さず結果に記録した。
- 各ファイルで frontmatter から id / enabled / owner / mode / schedule（kind・every・time）を簡易パースし、読めた項目を記録。種別は frontmatter の schedule.kind を優先し、ファイル名・パスで補完。
- メールアドレス形式は正規表現一致件数だけを数え、文字列は抽出していない。

## 主要結果（audit-027-results.json より）
- ディスク上の定義ファイル総数: 45件（cron.d 17件、goals配下 28件、system-cron.d 0件=不在）
- cron.d の内訳: _archive 16件、現行（minutely/heartbeat）1件。daily/hourly/weekly/monthly/runonce/secondly/yearly の各フォルダは空だった
- _archive・_invalid を除く現行ファイル: 29件（cron.d 1件=heartbeat、goals 28件）
- 種別（現行29件）: daily 16件、interval 6件、runonce 5件、weekly 2件
- 種別（全45件）: daily 25件、interval 10件、runonce 6件、weekly 4件
- enabled: 45件全てでパース可能。有効44件、無効1件（muse-use-cases-report-20261106。スナップショットの無効1件と一致）
- フィールドのパース可能数（45件中）: id 45、enabled 45、mode 45、schedule 45、owner 38（残り7件はowner無し。現行ではheartbeatの1件のみがowner無し）
- mode: task 44件、heartbeat 1件
- サイズ: 合計178,188バイト、中央値2,776バイト、平均3,959.7バイト、最小212バイト、最大22,100バイト（ai-paper-explainer、goals/note-10-000配下）
- dailyの発火時刻の重複（現行）: 09:46:00 が2件（github-repo-articles-daily-sync、mini-pc-price-watch）、23:46:00 が2件（github-calendar-daily-log、x-activity-calendar-nightly）。現行dailyの発火時刻は14種類
- 推定発火回数/日（方法: daily=1、weekly=1/7、interval=24時間÷間隔、runonce=0）: 現行29件で224.29回/日。内訳の中心は interval（heartbeat 30m=48回、chimera-request-processor 15m=96回、1h×2件=48回、2h=12回、6h=4回、計208回）。全45件では425.57回/日（_archiveの旧定義を含むため現行の運用実態ではない）
- メールアドレス形式の一致: 全45件で計8件、6ファイル。現行ファイルでは計4件、3ファイル。文字列は抽出していない

## スナップショット51件との突合（差異を隠さない）
- 単純比較: スナップショット51件 vs ディスク総数45件（差6件）、vs ディスク現行29件（差22件）
- 内訳による整合確認（件数レベルでは完全に一致する）:
  - スナップショット51件から、ディスク定義ファイルが1件も無いシステムジョブ（feed-pulse 24件、deterministic-doctor、profile-image の計26件）を引くと25件
  - ディスク現行29件から、発火日が過去でスナップショットに残っていないrunonce 4件（repo-article-8-screenshot-retry 2026-11-23、x-activity-backfill-resume-20261106、同-pm、x-note-collector-archive-merge。いずれもファイル上は enabled=true のまま）を引くと25件
  - 25件 = 25件 で一致。無効の muse-use-cases-report-20261106 は両方に存在する
  - ただしこの整合は「件数とIDの対応づけ」による説明であり、スナップショット側の全ID一覧を本監査は保持していないため、25件全てのID一致までは未検証（限界に明記）
- _archive の16件は旧版コピー: うち12件は現行にも同IDが存在し、4件（agentic-feature-tour、ai-news-publish-retry、musio-download-watchdog、xin-zhao-aimoderu-daily-refresh）は現行に無い

## 再実行
- audit027.py を2回実行し、集計値の一致を確認する（結果は rerun-summary に記録）
