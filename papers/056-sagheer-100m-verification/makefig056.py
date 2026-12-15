import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
# Panel A: claimed vs actual size (decimal MB)
labels=["F16","Q8_0"]; claimed=[200,107]; actual=[200927040/1e6,107338560/1e6]
x=range(len(labels)); w=0.36
axes[0].bar([i-w/2 for i in x], claimed, w, label="card (MB)")
axes[0].bar([i+w/2 for i in x], actual, w, label="actual (MB)")
for i,v in enumerate(actual): axes[0].text(i+w/2, v+6, f"{v:.1f}", ha="center", fontsize=8)
axes[0].set_xticks(list(x)); axes[0].set_xticklabels(labels); axes[0].set_ylabel("MB (decimal)")
axes[0].set_title("GGUF size: card vs actual bytes"); axes[0].legend(fontsize=8); axes[0].set_ylim(0,235)
# Panel B: own arithmetic probe by operation
ops=["add\n20 items","sub\n10 items","mul\n15 items","div\n5 items","total\n50 items"]
acc=[100.0,70.0,93.3,100.0,92.0]
axes[1].bar(ops, acc, color="#4C78A8")
axes[1].axhline(82.2, color="#E45756", linestyle="--", label="card chat-test arithmetic 82.2%")
for i,v in enumerate(acc): axes[1].text(i, v+2, f"{v:.1f}%" if v!=93.3 else "93.3%", ha="center", fontsize=8)
axes[1].set_ylabel("accuracy (%)"); axes[1].set_ylim(0,115)
axes[1].set_title("Own arithmetic probe (greedy, F16)"); axes[1].legend(fontsize=8)
plt.tight_layout(); plt.savefig("fig1-size-and-arith.png", dpi=200)
print("saved")
