# Diagram check record — Paper 042 (2026-12-05)
Engine: gpt-image-2 via OpenAI API.
Files in ~/workspace/goals/goal/hidden_files/illustrations/2026-12-05-042/

## diagram1-design.png (資料図1: 検証デザイン)
Attempt 1: labels exact, but Pair B showed a wrench (paper's subject is a coin) and the rust direction was reversed (clean left, rusty right) — REJECTED for structural error.
Attempt 2 (adopted): woman with glasses -> without glasses; rusty brown coin -> smooth silver coin on wooden table. Labels exact: 'Negative Prompt Test: Two Pairs', 'Pair A: negative word glasses', 'Pair B: negative word rusty', 'Fixed: seed 42, 512 x 512, 20 steps'. All match Ch.3. PASS on check and second look.

## diagram2-results.png (資料図2: 結果の要約)
Attempt 1: labels/numbers exact, but the rust icon read as corrosion increasing — REJECTED for ambiguous direction.
Attempt 2 (adopted): half-rusty / half-smooth coin icon. Labels exact: 'Result: Target Gone, Context Changed', 'Glasses: visible to not visible', 'Rust: weakened, degree disputed', 'Generation: 979.94-1146.24 s each'. Numbers match Ch.4 table. PASS on check and second look.

## cover 042.jpg
make_cover.py (gpt-image-2): title '眼鏡は消えたが人物も変化', subtitle 'SD1.5実生成5枚、論文の成功率は63.46%'. Text exact visually; 63.46% is the paper's GPT-4V baseline RSR as stated in the article. PASS.
