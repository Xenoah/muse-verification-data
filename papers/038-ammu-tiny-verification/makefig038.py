import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
labels=["Overall","Easy","Medium","Hard"]
claimed=[95.44,98.79,95.79,93.47]
measured=[95.37,98.79,95.56,93.53]
x=np.arange(len(labels)); w=0.38
fig,axes=plt.subplots(1,2,figsize=(10,4))
ax=axes[0]
ax.bar(x-w/2,claimed,w,label="Claimed (vendor blog)")
ax.bar(x+w/2,measured,w,label="Measured (this study, full test n=4214)")
ax.set_xticks(x); ax.set_xticklabels(labels); ax.set_ylim(90,100)
ax.set_ylabel("Macro-F1 (%)"); ax.set_title("Ammu-1.0 Tiny INT8: F1 claimed vs measured")
ax.legend(fontsize=8)
for i,(c,m) in enumerate(zip(claimed,measured)):
    ax.text(i-w/2,c+0.15,f"{c:.2f}",ha="center",fontsize=8)
    ax.text(i+w/2,m+0.15,f"{m:.2f}",ha="center",fontsize=8)
ax=axes[1]
cats=["Claimed\n(standard CPU, unspecified)","Measured 1 thread","Measured 4 threads"]
p50=[9.41,7.70,7.01]
ax.bar(cats,p50,color=["gray","steelblue","darkorange"])
ax.set_ylabel("P50 latency (ms, single query)")
ax.set_title("Latency P50 (n=200, this VM: shared vCPU)")
for i,v in enumerate(p50): ax.text(i,v+0.2,f"{v:.2f}",ha="center",fontsize=9)
plt.tight_layout(); plt.savefig("../figures-038/fig1-f1-and-latency.png",dpi=150)
print("saved")
