# Diagram check record — Paper 041 (2026-12-05)
Engine: gpt-image-2 via OpenAI API.
Files in ~/workspace/goals/goal/hidden_files/illustrations/2026-12-05-041/

## diagram1-census.png (資料図1: パラメータ全数集計)
Attempt 1: labels/numbers exact, but bar lengths did not encode values (all bars same total length) — REJECTED for misleading structure.
Attempt 2 (adopted): table form, no bars. Title 'Parameter Census: Exact Match', rows Total 41,425,219 / Flow LM 31,523,521 / Codec Decoder 9,901,698, box 'Text table: 6001 x 512'. All exact vs Ch.1/Ch.3. PASS on check and second look.

## diagram2-rtf.png (資料図2: RTFとスレッド)
Attempt 1 (adopted): title 'RTF: Slower With More Threads', bars '1 thread: 14.5-15.0%', '4 threads: 18.9-23.2%', 'Real time limit: 100%'. All exact vs Ch.3, bar proportions roughly proportional. PASS on check and second look.

## cover 041.jpg
make_cover.py (gpt-image-2): title '41,425,219要素は正確', subtitle 'LinnetTTS検証：参照MD5はAMD機で再現せず、RTFは14.5%'. Text exact visually. PASS.
