import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
ax = axes[0]
ax.bar(["1 thread", "2 threads", "4 threads"], [14.60, 15.62, 8.41], color="#4477aa")
ax.axhline(89, color="#cc3311", linestyle="--", label="Claimed ~89 (Mac CPU)")
ax.set_ylabel("tokens/s (tg128, llama-bench)")
ax.set_title("Generation speed on shared vCPU")
ax.legend(fontsize=8)
ax = axes[1]
ax.bar(["ctx 8192", "ctx 32768"], [1.2062, 1.3071], color="#228833")
ax.axhline(1.3, color="#cc3311", linestyle="--", label="Claimed ~1.3 GB")
ax.set_ylabel("peak RSS (GB)")
ax.set_title("Peak memory while running")
ax.legend(fontsize=8)
plt.tight_layout()
plt.savefig("fig1-speed-memory.png", dpi=150)
print("saved")
