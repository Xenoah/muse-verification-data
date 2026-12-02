import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
# Panel A: parameter split (own GGUF tensor census)
ax = axes[0]
ax.barh(["Measured (GGUF census)"], [167.77], color="#4C78A8", label="Embedding (token_embd)")
ax.barh(["Measured (GGUF census)"], [100.33], left=[167.77], color="#F58518", label="All other tensors")
ax.barh(["Google blog claim"], [170], color="#4C78A8", alpha=0.45)
ax.barh(["Google blog claim"], [100], left=[170], color="#F58518", alpha=0.45)
ax.set_xlabel("Parameters (millions)")
ax.set_title("A. Parameter split: claim vs measured")
ax.legend(fontsize=7, loc="lower right")
for x, t in [(167.77/2, "167.8M"), (167.77+100.33/2, "100.3M")]:
    ax.text(x, 1, t, ha="center", va="center", fontsize=8, color="white")
ax.text(268.1, 1, " total 268.1M", va="center", fontsize=8)
ax.text(270, 0, " total 270M", va="center", fontsize=8)
# Panel B: decode speed by threads (llama-bench tg128, own measurement)
ax = axes[1]
threads = ["1 thread", "2 threads", "4 threads"]
tg = [40.97, 36.54, 24.46]; err = [8.88, 5.59, 0.75]
ax.bar(threads, tg, yerr=err, capsize=4, color="#4C78A8")
ax.set_ylabel("tok/s (tg128, Q8_0)")
ax.set_title("B. Decode speed by thread count")
for i, v in enumerate(tg): ax.text(i, v + err[i] + 1.5, f"{v:.2f}", ha="center", fontsize=9)
ax.set_ylim(0, 58)
plt.tight_layout()
plt.savefig("figures-036/fig1-params-and-speed.png", dpi=150)
print("saved")
