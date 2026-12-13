import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 3, figsize=(10, 3.2))
# file size: card label vs actual decimal MB
axes[0].bar(["Q4 card\n119.1", "Q4 actual\n124.92", "Q8 card\n126.4", "Q8 actual\n132.58"], [119.1,124.92,126.4,132.58], color=["#999999","#c0392b","#999999","#c0392b"])
axes[0].set_title("File size (MB, decimal)"); axes[0].set_ylabel("MB")
axes[1].bar(["Card claim\n50-60", "Q4 measured\n63.8", "Q8 measured\n61.3"], [55,63.8,61.3], color=["#999999","#2471a3","#2471a3"])
axes[1].set_title("Latency per candidate (ms)"); axes[1].set_ylabel("ms")
axes[2].bar(["Card table\n550.3", "Q4 measured\n277.4*", "Q8 measured\n280.0*"], [550.3,277.4,280.0], color=["#999999","#2471a3","#2471a3"])
axes[2].set_title("Peak RSS (MiB) *server c512"); axes[2].set_ylabel("MiB")
plt.tight_layout(); plt.savefig("fig1-card-vs-measured.png", dpi=150)
print("saved")
