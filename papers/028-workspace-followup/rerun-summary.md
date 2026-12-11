# Self-factcheck rerun (2026-11-24)
Rerun of audit028.py: total_files 111,724 (+33 vs snapshot), total_bytes 43,503,090,316 (+4,150,516), dirs 15,455 (+9), symlinks 139 (same), errors 0, email-pattern paths 25 (same).
Diff is explained by files created by this prep run itself (paper draft, figure, audit outputs) and ongoing agent activity during the interval. Key folders musio-bgm (25,976,250,355 bytes) and research-002 (7,730,814,577 bytes / 6,402 files) were byte-identical in both runs.
Derived values recomputed from the snapshot and Paper 011 baseline: byte growth +258.15% (3.581x), musio-bgm share of growth 82.85%, .wav share 53.39%, growth excluding musio-bgm +44.27% - all match the draft (rounded). Paper contains 0 email-pattern strings; disclaimer block and Chapter headings (Ch.1-7) verified.
Verdict: self-factcheck PASS. Canonical evidence remains the first snapshot (audit-028-results.json restored from rerun-before.json).
