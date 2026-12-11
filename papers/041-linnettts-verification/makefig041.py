import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
t1=json.load(open("bench-t1.json")); t4=json.load(open("bench-t4.json"))
labels=["44 chars","99 chars","321 chars"]
r1=[s["rtf"]*100 for s in t1["sentences"]]; r4=[s["rtf"]*100 for s in t4["sentences"]]
x=range(3); w=0.38
fig, ax = plt.subplots(figsize=(7.2,4.2))
ax.bar([i-w/2 for i in x], r1, w, label="1 thread (measured)")
ax.bar([i+w/2 for i in x], r4, w, label="4 threads (measured)")
ax.axhline(100, color="red", ls="--", lw=1, label="real-time limit (100%)")
ax.axhline(10.6, color="gray", ls=":", lw=1, label="vendor i9 total, 1 thread (10.6%)")
ax.set_xticks(list(x)); ax.set_xticklabels(labels); ax.set_ylabel("RTF (%)")
ax.set_title("LinnetTTS sentence RTF on shared vCPU VM (vendor bench script, median of 3)")
ax.legend(fontsize=8); ax.set_ylim(0,115)
for i,(a,b) in enumerate(zip(r1,r4)):
    ax.text(i-w/2, a+2, f"{a:.1f}", ha="center", fontsize=9)
    ax.text(i+w/2, b+2, f"{b:.1f}", ha="center", fontsize=9)
fig.tight_layout(); fig.savefig("fig1-rtf-threads.png", dpi=150)
print("saved")
