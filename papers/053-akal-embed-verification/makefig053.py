import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
# Left: semantic margin, card table vs this probe (different corpora)
labels = ["Indo Q4_K_M", "E5 Q4_K_M"]
card = [0.2676, 0.0573]
meas = [0.3014, 0.0641]
x = range(2)
axes[0].bar([i - 0.2 for i in x], card, width=0.4, label="Card table (author corpus)")
axes[0].bar([i + 0.2 for i in x], meas, width=0.4, label="This probe (12 docs / 8 queries)")
for i, (c, m) in enumerate(zip(card, meas)):
    axes[0].text(i - 0.2, c + 0.008, f"{c:.4f}", ha="center", fontsize=8)
    axes[0].text(i + 0.2, m + 0.008, f"{m:.4f}", ha="center", fontsize=8)
axes[0].set_xticks(list(x)); axes[0].set_xticklabels(labels)
axes[0].set_ylabel("Mean hard-negative margin")
axes[0].set_title("Semantic margin: card vs measured\n(ratio 4.6x claimed, 4.70x measured)")
axes[0].legend(fontsize=7); axes[0].set_ylim(0, 0.36)
# Right: fidelity
axes[1].bar(["Card: Q4 vs FP32", "Measured: Q4 vs Q8 (proxy)"], [0.993366, 0.993525], width=0.5,
            color=["#888888", "#4472c4"])
for i, v in enumerate([0.993366, 0.993525]):
    axes[1].text(i, v - 0.004, f"{v:.6f}", ha="center", fontsize=8, color="white")
axes[1].set_ylim(0.985, 1.0); axes[1].set_ylabel("Cosine similarity (mean, 40 texts for measured)")
axes[1].set_title("Quantization fidelity")
plt.tight_layout()
plt.savefig("fig1-card-vs-measured.png", dpi=200)
print("saved")
