# Paper 058 self-check addendum (2026-12-17, prep run)

Purpose: re-verify the bpw correction that was applied to the draft after the
original self-check (2026-12-10) and after ChatGPT rounds 1-2. The correction
reverses the original conclusion: the card's bpw column is correct; the
original recompute used whole-file bytes and was a definition mismatch.

Evidence collected this run (all primary, ¥0):
- Downloaded only the first 1 MiB (HTTP Range) of the 23 GGUF variants not
  previously downloaded in full, from Jadro-ML/Nejtron-100M-Base-GGUF at the
  pinned commit 8c6fb85138cefd5ba53278c8dcda12be63ee7079 (headers/ folder in
  audit-058).
- Parsed all 30 GGUF headers with gguf_header_parse.py (same parser as paper
  059): data_start, tensor count, total element count per file.
  Result saved as data-start-058.json.

Recompute results:
- data_start: F16 = 199,840 bytes; the other 29 files = 200,064 bytes each.
  Matches the corrected draft section 4.2 exactly.
- Total parameters: 105,404,160 and 128 tensors in all 30 files.
- bpw, whole-file basis ((bytes x 8) / 105,404,160, 1dp): 25/30 match the
  card; the same 5 mismatches as the original self-check (Q5_1, Q4_0,
  IQ3_XS, IQ2_XS, IQ1_S).
- bpw, tensor-data basis (((bytes - data_start) x 8) / 105,404,160, 1dp):
  30/30 match the card.
- Constant-subtraction scan: any constant in 176,329..280,200 bytes yields
  30/30; the measured data_start (~200 KB) lies inside that range.

Archive updates this run:
- bpw-table.csv replaced with a dual-basis table (file basis and tensor
  basis, with per-file data_start and match flags).
- data-start-058.json and gguf_header_parse.py added to the archive folder.

Verdict: the corrected draft's bpw claims are fully supported by primary
evidence. PASS.
