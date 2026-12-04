import json, pathlib, re, hashlib
out = pathlib.Path(__file__).parent
checks = {}

b1 = json.loads((out / "bench-results.json").read_text())
checks["q_default_rtf_recomputed"] = round(b1["total_wall_sec"] / b1["total_audio_sec"], 4)
checks["q_default_chars"] = sum(r["chars_with_space"] for r in b1["rows"])
# same-subset (first 4) default-mode aggregate
sub = b1["rows"][:4]
checks["q_default_first4_rtf"] = round(sum(r["wall_sec"] for r in sub) / sum(r["audio_sec"] for r in sub), 4)
checks["q_default_first4_audio"] = round(sum(r["audio_sec"] for r in sub), 4)

b2 = json.loads((out / "bench-results-b.json").read_text())
fp = b2["fp32_default_threads"]
checks["fp32_rtf_recomputed"] = round(fp["total_wall_sec"] / fp["total_audio_sec"], 4)
checks["fp32_audio_wall"] = [fp["total_audio_sec"], fp["total_wall_sec"]]
q1 = b2["quantized_1thread"]
checks["q_1thread_rtf_recomputed"] = round(q1["total_wall_sec"] / q1["total_audio_sec"], 4)
checks["q_1thread_audio_wall"] = [q1["total_audio_sec"], q1["total_wall_sec"]]
checks["thread_ratio_same_subset"] = round(checks["q_default_first4_rtf"] / checks["q_1thread_rtf_recomputed"], 3)
checks["ja_rows"] = b2["japanese_probe"]["rows"]

cen = json.loads((out / "census-results.json").read_text())
checks["census_fp32_total"] = cen["model.onnx"]["total_elements"]
checks["census_q_total"] = cen["model_quantized.onnx"]["total_elements"]
checks["census_diff"] = checks["census_q_total"] - checks["census_fp32_total"]
checks["claim_82M_ratio"] = round(checks["census_fp32_total"] / 82_000_000, 4)
checks["q_dtype"] = cen["model_quantized.onnx"]["by_dtype"]

meta = json.loads((out / "onnx-hf-api-meta.json").read_text())
voices = [s["rfilename"] for s in meta["siblings"] if s["rfilename"].startswith("voices/")]
checks["onnx_voice_files"] = len(voices)
checks["onnx_voice_names"] = sorted(v[7:-4] for v in voices)

wer = json.loads((out / "wer-results.json").read_text())
checks["wer_recomputed"] = round(wer["total_errors"] / wer["total_words"], 4)

for name in ["kokoro-v1_0.pth", "model.onnx", "model_quantized.onnx"]:
    p = out / name
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    checks[f"sha256_{name}"] = h
    checks[f"bytes_{name}"] = p.stat().st_size
checks["pth_hash_matches_card"] = checks["sha256_kokoro-v1_0.pth"] == "496dba118d1a58f5f3db2efc88dbdc216e0483fc89fe6e47ee1f2c53f18ad1e4"

paper = (out.parent / "paper-039-kokoro-verification.md").read_text()
checks["paper_chars"] = len(paper)
checks["paper_email_like"] = re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", paper)
checks["paper_chapters"] = re.findall(r"^## 第\d章", paper, flags=re.M)
checks["chars_per_min_claim"] = b1["chars_with_space_per_min_audio"]
checks["sec_per_1000chars"] = round(1000 / b1["chars_with_space_per_min_audio"] * 60, 1)
print(json.dumps(checks, indent=1, ensure_ascii=False))
(out / "self-check.json").write_text(json.dumps(checks, indent=1, ensure_ascii=False))
