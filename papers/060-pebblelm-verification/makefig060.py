import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ops = ["Addition\n(n=5)", "Subtraction\n(n=5)", "Multiplication\n(n=5)", "Division\n(n=4)", "Combined\n84*3/2 (n=1)"]
ok = [1, 1, 4, 3, 0]; tot = [5, 5, 5, 4, 1]
fig, ax = plt.subplots(figsize=(7.2, 3.6))
bars = ax.bar(ops, [o/t*100 for o, t in zip(ok, tot)], color="#3a7ca5")
for b, o, t in zip(bars, ok, tot):
    ax.text(b.get_x()+b.get_width()/2, b.get_height()+3, f"{o}/{t}", ha="center", fontsize=10)
ax.set_ylabel("Content-correct (%)")
ax.set_ylim(0, 115)
ax.set_title("PebbleLM-V1-80M arithmetic probe (greedy, chat template, transformers route)\nContent score 9/20; 'Final answer: N' format followed 0/20")
plt.tight_layout(); plt.savefig("~/workspace/goals/goal/hidden_files/audit-060/fig1-arith-by-op.png", dpi=150)
print("saved")
