import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
models=["F16","Q8_0","Q4_K_M","IQ1_S","Q1_0"]
ppl=[5.5501,5.5647,5.6892,8.8968,1540.6449]
sizes=[104.1,55.4,32.2,13.3,10.4]
fig,ax=plt.subplots(figsize=(7,4))
ax.plot(sizes,ppl,"o-")
for s,p,m in zip(sizes,ppl,models):
    ax.annotate(f"{m}\n{p:.2f}" if p<100 else f"{m}\n{p:.0f}",(s,p),textcoords="offset points",xytext=(0,8),ha="center",fontsize=8)
ax.set_yscale("log")
ax.set_xlabel("File size (MB, card values)")
ax.set_ylabel("Perplexity (llama.cpp, stories3, log scale)")
ax.set_title("Nejtron-50M: quantisation ladder (own measurements)")
ax.grid(True,which="both",alpha=0.3)
fig.tight_layout()
fig.savefig("fig1-quant-ladder.png",dpi=150)
print("saved")
