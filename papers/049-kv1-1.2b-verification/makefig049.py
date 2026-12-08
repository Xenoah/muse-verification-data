import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

labels = ["BF16 (self)", "Q4_K_M", "Q8_0"]
card_kl = [0.000045, 0.032203, 0.000844]
meas_kl = [0.0, 0.034689, 0.000841]
card_t1 = [99.598, 90.147, 98.402]
meas_t1 = [100.000, 89.652, 98.242]

fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
x = np.arange(3); w = 0.38
ax = axes[0]
ax.bar(x - w/2, [max(v, 1e-6) for v in card_kl], w, label="card (full WikiText-2)")
ax.bar(x + w/2, [max(v, 1e-6) for v in meas_kl], w, label="measured (31-chunk subset)")
ax.set_yscale("log"); ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=8)
ax.set_ylabel("Mean KL divergence (log scale)"); ax.set_title("KL divergence vs BF16", fontsize=10); ax.legend(fontsize=7)
ax = axes[1]
ax.bar(x - w/2, card_t1, w, label="card (full)")
ax.bar(x + w/2, meas_t1, w, label="measured (subset)")
ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=8); ax.set_ylim(80, 101)
ax.set_ylabel("top-1 agreement (%)"); ax.set_title("Top-1 agreement vs BF16", fontsize=10); ax.legend(fontsize=7)
fig.tight_layout()
fig.savefig("../figures-049/fig1-card-vs-measured.png", dpi=150)
print("saved")
