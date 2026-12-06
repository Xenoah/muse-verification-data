import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
ax = axes[0]
quants = ["Q3_K_M", "Q4_K_M", "Q5_K_M", "Q6_K", "Q8_0"]
claim = [325, 373, 418, 467, 604]
actual = [331.05, 378.33, 423.83, 472.17, 609.82]
x = range(len(quants))
ax.bar([i - 0.2 for i in x], claim, width=0.4, label="card claim (MiB)")
ax.bar([i + 0.2 for i in x], actual, width=0.4, label="actual file (MiB)")
ax.set_xticks(list(x)); ax.set_xticklabels(quants, fontsize=8)
ax.set_ylabel("MiB"); ax.set_title("File size: claim vs actual", fontsize=10); ax.legend(fontsize=8)
ax = axes[1]
ctx = ["2048", "8192", "40960"]
rss = [0.917, 1.622, 5.205]
ax.bar(ctx, rss, width=0.5)
ax.axhline(0.7, color="red", linestyle="--", label="card load estimate ~0.7 GB")
ax.set_ylabel("peak RSS (GB)"); ax.set_xlabel("context size")
ax.set_title("Peak RSS by context (Q4_K_M)", fontsize=10); ax.legend(fontsize=8)
for i, v in enumerate(rss): ax.text(i, v + 0.12, f"{v:.2f}", ha="center", fontsize=9)
plt.tight_layout(); plt.savefig("fig1-size-rss.png", dpi=150)
print("saved")
