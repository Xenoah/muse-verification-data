import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
tasks=["ARC-E","ARC-C","HellaSwag","LAMBADA","PIQA","Winogrande","SciQ"]
card=[44.53,27.13,34.41,34.85,64.09,51.70,73.10]
repo=[45.08,25.68,33.80,34.60,63.98,51.85,72.50]
x=range(len(tasks)); w=0.38
fig,ax=plt.subplots(figsize=(8,4.2))
ax.bar([i-w/2 for i in x],card,w,label="Card: v4 Chat (DPO) column")
ax.bar([i+w/2 for i in x],repo,w,label="Repo eval JSON (SFT checkpoint)")
ax.set_xticks(list(x)); ax.set_xticklabels(tasks); ax.set_ylabel("score")
ax.set_title("MiDo-70M v4: card table vs the only raw eval file in the repo")
ax.legend(); ax.set_ylim(0,80)
plt.tight_layout(); plt.savefig("fig1-card-vs-repo.png",dpi=150)
print("saved")
