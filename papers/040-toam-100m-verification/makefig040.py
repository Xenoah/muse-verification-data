import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
s=json.load(open("bench-summary.json"))
labels=["Q8_0\n1 thread","Q8_0\n4 threads","F16\n4 threads"]
med=[s["runs-q8-t1.json"]["median_wall_ms"], s["runs-q8-t4.json"]["median_wall_ms"], s["runs-f16-t4.json"]["median_wall_ms"]]
fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
ax=axes[0]
bars=ax.bar(labels, med, color=["#2e7d6b","#b0562f","#b0562f"])
ax.axhline(330, color="#888", linestyle="--", linewidth=1)
ax.text(2.45, 380, "model card CPU claim\n(16 threads): 280-330 ms", fontsize=7, ha="right", color="#555")
for b,v in zip(bars, med): ax.text(b.get_x()+b.get_width()/2, v+90, f"{v:,.0f} ms", ha="center", fontsize=9)
ax.set_ylabel("median latency (ms, wall clock)")
ax.set_title("TOAM-100M v0.2 latency on shared vCPU VM (n=20)", fontsize=10)
ax.set_ylim(0, 4000)
ax=axes[1]
cats=["single\n(10)","no-fit\n(3)","parallel\n(4)","missing value\n(3)"]
vals=[9,3,3,1]; tots=[10,3,4,3]
ax.bar(cats, tots, color="#dddddd")
ax.bar(cats, vals, color="#2e7d6b")
for i,(v,t) in enumerate(zip(vals,tots)): ax.text(i, v+0.15, f"{v}/{t}", ha="center", fontsize=9)
ax.set_ylabel("exact matches")
ax.set_title("Probe exact matches by category (Q8_0, 4 threads)", fontsize=10)
ax.set_ylim(0, 11)
plt.tight_layout()
plt.savefig("fig1-latency-probes.png", dpi=150)
print("saved")
