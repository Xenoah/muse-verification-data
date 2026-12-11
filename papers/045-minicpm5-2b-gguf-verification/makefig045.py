#!/usr/bin/env python3
"""Figure for paper 045 from this paper's own measurements only."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))

# Left: generation speed by threads (llama-bench tg128) + card T4 claim line
ax = axes[0]
threads = ["1 thread", "2 threads", "4 threads"]
tg = [9.38, 11.23, 6.06]
ax.bar(threads, tg, color="#4C78A8")
ax.axhline(102.6, color="#E45756", linestyle="--", linewidth=1.2)
ax.text(2.45, 104, "card claim (Tesla T4): 102.6 tok/s", color="#E45756", ha="right", fontsize=8)
ax.set_ylabel("generation tok/s (llama-bench tg128)")
ax.set_title("CPU generation speed by thread count")
ax.set_ylim(0, 118)
for i, v in enumerate(tg):
    ax.text(i, v + 2, f"{v:.2f}", ha="center", fontsize=9)

# Right: memory — card VRAM (ctx8192, GPU) vs measured CPU RSS (ctx8192) vs RSS at ctx131072 f16 KV (OOM)
ax = axes[1]
labels = ["card VRAM\nctx 8192 (GPU)", "measured RSS\nctx 8192 (CPU)", "measured RSS\nctx 131072 f16 KV\n(OOM, never started)"]
vals = [1861, 2370.9, 5514.4]
colors = ["#BAB0AC", "#4C78A8", "#E45756"]
ax.bar(labels, vals, color=colors)
ax.set_ylabel("MiB")
ax.set_title("Memory: claim vs measured peak RSS")
for i, v in enumerate(vals):
    ax.text(i, v + 120, f"{v:,.0f}", ha="center", fontsize=9)
ax.set_ylim(0, 6300)

plt.tight_layout()
plt.savefig("fig1-speed-memory.png", dpi=150)
print("saved fig1-speed-memory.png")
