# 第29回 証跡メモ（2026-11-25）
- 対象: ~/workspace 配下の .git を持つディレクトリ全数（os.walk、シンボリックリンクは追わない、.git内部は走査しない）
- 手法: audit029.py が各リポジトリで git rev-list / for-each-ref / remote / status --porcelain / log を読み取り専用で実行し、.git の lstat 合計も集計。remote URL はホスト名のみ記録し、URL自体・認証情報は記録しない。ローカルパスremoteは (local-path) と表記。
- 結果: audit-029-results.json。リポジトリ6件、HEADコミット合計552、全ref合計554、ブランチ合計8、.git合計691,439,538バイト、clean 4 / dirty 2、空0、detached 0、remote無し1、github.com 4、ローカルパス1。
- 再実行照合: 分類ラベル1件の意図的修正を除き全値一致（first-run.json と比較）。
- 先行研究チェック（2026-11-25、ブラウザ検索 日英2クエリ）: 複数リポジトリの状態を一覧するツール（gfold、gitroster、dirtygit等）や単一リポジトリ分析ツールは存在したが、本エージェント自身の作業領域にあるリポジトリ全数の実測報告は確認できなかった。独自性は手法・ツールではなく本システム自身の実データに限定する。
- 限界: シンボリックリンク先（Spaceの実体等）は os.walk の followlinks=False のため対象外。bareリポジトリは .git ディレクトリを持たない形では検出されない。作業ツリーのファイル内容は読んでいない。
