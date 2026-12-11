import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
labels=["Paper 011\n2026-11-16","Paper 028\n2026-11-24"]
vals=[12145566165/1e9,43498939800/1e9]
fig,axes=plt.subplots(1,2,figsize=(10,4))
axes[0].bar(labels,vals,color=["#888","#2a7"]); axes[0].set_ylabel("GB (1e9 bytes)"); axes[0].set_title("Total workspace bytes")
for i,v in enumerate(vals): axes[0].text(i,v+0.8,f"{v:.2f}",ha="center")
tops=["musio-bgm","research-002","chimera-song","tools","christmas-house"]
tb=[25976250355,7730814577,1874540924,1509288720,1363657323]
axes[1].barh(tops[::-1],[x/1e9 for x in tb[::-1]],color="#47a"); axes[1].set_xlabel("GB"); axes[1].set_title("Top top-level folders 2026-11-24")
plt.tight_layout(); plt.savefig("~/workspace/goals/goal/hidden_files/figures-028/fig1-workspace-followup.png",dpi=150)
print("ok")
