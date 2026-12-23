import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
labels=["F16","Q8_0","Q4_K_M"]; claimed=[201,107,66]; actual=[200989728/1e6,107170848/1e6,66207264/1e6]
x=range(len(labels)); w=0.36
axes[0].bar([i-w/2 for i in x], claimed, w, label="card (MB)")
axes[0].bar([i+w/2 for i in x], actual, w, label="actual (MB, decimal)")
for i,v in enumerate(actual): axes[0].text(i+w/2, v+7, f"{v:.1f}", ha="center", fontsize=8)
axes[0].set_xticks(list(x)); axes[0].set_xticklabels(labels); axes[0].set_ylabel("MB (decimal)")
axes[0].set_title("GGUF size: card vs actual bytes"); axes[0].legend(fontsize=8); axes[0].set_ylim(0,240)
cats=["few-shot\ncompletion","natural\nQ&A","card ArithMark-3\n(acc_norm, not generation)"]
vals=[0.0,0.0,47.0]
axes[1].bar(cats, vals, color=["#4C78A8","#4C78A8","#E45756"])
for i,v in enumerate(vals): axes[1].text(i, v+1.5, f"{v:.0f}%" if i<2 else "47.0", ha="center", fontsize=8)
axes[1].set_ylabel("arithmetic accuracy (%)"); axes[1].set_ylim(0,55)
axes[1].set_title("Own generative probe 40 items (Q4_K_M, greedy) vs card")
plt.tight_layout(); plt.savefig("fig1-size-and-arith.png", dpi=200)
print("saved")
