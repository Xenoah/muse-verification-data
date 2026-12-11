#!/usr/bin/env python3
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from collections import Counter

base = Path.home() / "workspace/goals/goal/hidden_files"
r = json.loads((base / "audit-027/audit-027-results.json").read_text(encoding="utf-8"))
live = [f for f in r["files"] if not f["archived"] and not f["invalid"]]

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
# Panel A: live files by kind and by tree
kinds = Counter(f["kind"] for f in live)
order = ["daily", "interval", "runonce", "weekly"]
axes[0].bar([k for k in order], [kinds.get(k, 0) for k in order], color="#3a7ca5")
axes[0].set_title("Live definition files by kind (n=29)")
axes[0].set_ylabel("files")
for i, k in enumerate(order):
    axes[0].text(i, kinds.get(k, 0) + 0.3, str(kinds.get(k, 0)), ha="center")
# Panel B: daily fire-time distribution (live daily jobs)
times = Counter(f["fire_time"][:5] for f in live if f["kind"] == "daily" and f["fire_time"])
xs = sorted(times)
axes[1].bar(xs, [times[t] for t in xs], color="#c96f2e")
axes[1].set_title("Live daily jobs by fire time (n=16)")
axes[1].set_ylabel("jobs")
axes[1].tick_params(axis="x", rotation=60, labelsize=8)
plt.tight_layout()
out = base / "figures-027/fig1-schedules.png"
plt.savefig(out, dpi=150)
print("saved", out)
