import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os
os.makedirs("../figures-034", exist_ok=True)
labels = ["Claim\n(Ryzen AI Max 395+)", "This VM\n2 threads", "This VM\n1 thread", "This VM\n4 threads"]
vals = [313, 69.47, 59.75, 36.77]
fig, ax = plt.subplots(figsize=(7.2, 4.2))
bars = ax.bar(labels, vals, color=["#888888", "#2a7f62", "#4a90a4", "#c0392b"])
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width()/2, v + 8, f"{v:g} tok/s", ha="center", fontsize=10)
ax.set_ylabel("Decode tg128 (tok/s), llama.cpp Q4_K_M")
ax.set_title("LFM2.5-350M decode speed: vendor claim vs measured on shared cloud VM")
ax.set_ylim(0, 350)
plt.tight_layout()
plt.savefig("../figures-034/fig1-decode-speed.png", dpi=150)
print("saved")
