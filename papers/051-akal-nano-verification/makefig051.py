import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

fig, axes = plt.subplots(1, 3, figsize=(11, 3.6))

# Panel 1: file sizes — card (MiB-labelled MB) vs actual MiB vs actual decimal MB
labels = ["Q4_0", "Q4_K_M", "Q8_0"]
card = [230.4, 241.4, 278.0]
mib = [241574624/1048576, 253115104/1048576, 291545824/1048576]
mb = [241574624/1e6, 253115104/1e6, 291545824/1e6]
x = np.arange(3); w = 0.27
ax = axes[0]
ax.bar(x-w, card, w, label="card (\"MB\")")
ax.bar(x, mib, w, label="actual MiB")
ax.bar(x+w, mb, w, label="actual MB (decimal)")
ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=8)
ax.set_ylabel("size"); ax.set_title("File size: card vs actual", fontsize=10); ax.legend(fontsize=6.5)

# Panel 2: tg128 card (i5-8250U) vs measured t2 (throttled VM)
card_tg = [96.7, 57.0, 71.4]
meas_tg = [54.24, 47.61, 48.37]
ax = axes[1]
ax.bar(x-w/2, card_tg, w, label="card tg128 (i5-8250U)")
ax.bar(x+w/2, meas_tg, w, label="measured tg128 t=2 (this VM)")
ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=8)
ax.set_ylabel("tok/s"); ax.set_title("Decode tg128: card vs measured", fontsize=10); ax.legend(fontsize=6.5)

# Panel 3: Q4_K_M peak RSS card vs measured (MiB)
ax = axes[2]
ax.bar([0, 1], [328.6, 348.9], 0.5, color=["#888888", "#C0504D"])
ax.set_xticks([0, 1]); ax.set_xticklabels(["card Q4_K_M\npeak RAM", "measured c2048\n(this VM)"], fontsize=8)
ax.set_ylabel("MiB"); ax.set_title("Peak RSS Q4_K_M", fontsize=10)
for i, v in enumerate([328.6, 348.9]): ax.text(i, v+8, f"{v:.1f}", ha="center", fontsize=8)
ax.set_ylim(0, 400)

fig.tight_layout()
fig.savefig("fig1-card-vs-measured.png", dpi=150)
print("saved")
