import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.4))
# decode tg128
ax = axes[0]
ax.bar(["Card low", "Card high", "Measured\n(this VM)"], [21.0, 28.4, 9.03], color=["#888888", "#888888", "#4477aa"])
ax.set_ylabel("tok/s (tg128, 4 threads)")
ax.set_title("Decode speed")
# prefill pp512
ax = axes[1]
ax.bar(["Card low", "Card high", "Measured\n(this VM)"], [62, 100, 40.54], color=["#888888", "#888888", "#4477aa"])
ax.set_ylabel("tok/s (pp512, 4 threads)")
ax.set_title("Prefill speed")
# RAM
ax = axes[2]
ax.bar(["Card claim\n(<938 MB)", "Measured\nctx2048", "Measured\nctx4096"], [938, 948.5, 956.6], color=["#888888", "#cc3311", "#cc3311"])
ax.set_ylabel("peak RSS (MiB)")
ax.set_title("Peak memory")
fig.suptitle("Akal-1B Q4_K_M: card claims (i5-8250U) vs measured (shared vCPU, 1.5-CPU quota) — different hardware", fontsize=9)
plt.tight_layout()
plt.savefig("fig1-claims-vs-measured.png", dpi=150)
print("saved")
