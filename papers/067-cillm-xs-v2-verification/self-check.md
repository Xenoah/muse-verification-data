# 067 セルフファクトチェック (2026-12-26, 執筆とは別パス)

生証跡との再照合:
- パラメータ数 49,730,598: logs/tensor-count.txt の TOTAL_ELEMENTS と一致。torch numel も一致
- 非埋め込み 41,341,990: 49,730,598 - 8,388,608 (tok_emb [16384,512]) = 41,341,990 再計算一致
- SHA-256: logs/sha256.txt とカード記載値が完全一致
- ファイルサイズ 198,959,000 bytes: stat 実測。FP32換算 49,730,598×4=198,922,392、差 36,608 はヘッダ
- ArithMark: data/arithmark-results/ の結果JSON・logs/arithmark.log と照合。acc_norm 37.80% (378/1000), acc 37.50% (375/1000), 評価 704.50秒。カテゴリ別 (time 100%/55, perimeter 66.67%, multiplication 59.46%, comparison 15.91%/44, two_step_subtraction 15.62%/32) はログの表と一致
- ARC-Easy: data/results-arc_easy.json summary と照合。acc_norm 1113/2376, acc 1253/2376
- ARC-Challenge: acc_norm 328/1172, acc 274/1172 = 23.38% 再計算一致
- PIQA: acc_norm 1168/1838, acc 1171/1838 = 63.71% 再計算一致
- カード内分数→%換算 (3366/10042=33.52 等) は全て再計算一致
- 生成プローブ: load 9.43秒, 32トークン生成 8.20秒, 出力文は test_load 実行時の実出力
- HellaSwag: 未検証と明記。途中値 (8320/40168シーケンス処理時点) は分数として一切記載していない
- 個人メールアドレス: 本文・証跡に含まれていないことを確認
- 免責ブロック・第X章形式・活用方法章の実測ひも付け: 確認済み

判定: 合格 (HellaSwag未検証は限界として明記済み)
