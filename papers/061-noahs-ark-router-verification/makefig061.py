import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
labels=["Author val 60\nF16 (claim 96.7)","Author val 60\nQ8_0 (claim 95.0)","Author val 60 +\ncard prompt F16","Own probe 60 +\neval prompt F16"]
vals=[95.0,95.0,21.7,58.3]
fig,ax=plt.subplots(figsize=(8,4.2))
bars=ax.bar(labels,vals,color=["#3a7ca5","#3a7ca5","#c0392b","#e67e22"])
ax.set_ylabel("Accuracy (%)"); ax.set_ylim(0,105); ax.set_title("Noah's Ark Router 126M: routing accuracy by condition (n=60 each)")
for b,v in zip(bars,vals): ax.text(b.get_x()+b.get_width()/2,v+2,f"{v}%",ha="center")
plt.tight_layout(); plt.savefig("fig1-claims-vs-measured.png",dpi=150)
print("ok")
