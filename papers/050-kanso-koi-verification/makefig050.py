import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# Own measured data only (audit-050): parameter counting conventions
labels = ["card claim\n\"1.7B\"", "tied counting\n(embd counted once)", "shipped tensor total\n(embd + output separate)"]
vals = [1.700, 1.720574976, 2.031739904]
fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
ax = axes[0]
ax.bar(range(3), vals, 0.55, color=["#888888", "#4C9F70", "#C0504D"])
ax.set_xticks(range(3)); ax.set_xticklabels(labels, fontsize=7.5)
ax.set_ylabel("parameters (billions)"); ax.set_title("Parameter count by counting convention", fontsize=10)
for i, v in enumerate(vals): ax.text(i, v + 0.05, f"{v:.3f}B", ha="center", fontsize=8)
ax.set_ylim(0, 2.3)
# File sizes: card (GB, 2dp) vs actual (bytes/1e9)
files = ["Q4_K_M", "Q5_K_M", "Q6_K", "Q8_0", "F16"]
card = [1.28, 1.47, 1.67, 2.17, 4.07]
actual = [1282439008/1e9, 1471805280/1e9, 1673006944/1e9, 2165038944/1e9, 4069678944/1e9]
x = np.arange(5); w = 0.38
ax = axes[1]
ax.bar(x - w/2, card, w, label="card (GB)")
ax.bar(x + w/2, actual, w, label="actual (bytes/1e9)")
ax.set_xticks(x); ax.set_xticklabels(files, fontsize=8)
ax.set_ylabel("size (GB, decimal)"); ax.set_title("File sizes: card vs actual (all match)", fontsize=10); ax.legend(fontsize=7)
fig.tight_layout()
fig.savefig("fig1-params-and-sizes.png", dpi=150)
print("saved")
