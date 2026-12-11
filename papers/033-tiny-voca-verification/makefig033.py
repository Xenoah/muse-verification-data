import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "bench-results.json")))
agg = d["aggregate"]
threads = [1, 2, 4]
vals = [agg[str(t)]["aggregate_rtf_x"] for t in threads]
os.makedirs(os.path.join(HERE, "..", "figures-033"), exist_ok=True)
fig, ax = plt.subplots(figsize=(7.2, 4.2))
bars = ax.bar([f"{t} thread(s)" for t in threads], vals, color=["#2e7d6b", "#7aa79c", "#c1662e"])
ax.axhline(70, color="#b00020", linestyle="--", linewidth=1.5, label="Claimed: ~70x (4 threads)")
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width()/2, v + 1.2, f"{v:.2f}x", ha="center", fontsize=11)
ax.set_ylabel("Aggregate speed vs real time (x)")
ax.set_title("tiny-voca ONNX on a weak shared cloud CPU\n16 utterances, 68.896 s of audio, median of 3 runs")
ax.set_ylim(0, 80)
ax.legend(loc="upper right")
fig.tight_layout()
out = os.path.join(HERE, "..", "figures-033", "fig1-rtf-by-threads.png")
fig.savefig(out, dpi=150)
print(out)
