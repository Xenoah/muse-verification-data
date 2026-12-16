import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

labels = ['F16', 'Q8_0', 'Q4_K_M', 'IQ1_S', 'Q1_0']
ppl = [5.5203, 5.5331, 5.5789, 8.7754, 5397.3533]
fig, ax = plt.subplots(figsize=(8, 4.2))
bars = ax.bar(labels, ppl, color=['#4c78a8','#4c78a8','#4c78a8','#f58518','#e45756'])
ax.set_yscale('log')
ax.set_ylabel('Perplexity on stories3.txt (llama.cpp, log scale)')
ax.set_title('Paper 058 Fig.1: Quantisation ladder vs measured perplexity (llama-perplexity, c=512)')
ax.axhline(3.3088, color='#54a24b', linestyle='--', label='Same file, transformers packed loss (PPL 3.31)')
ax.axhline(2.7254, color='#54a24b', linestyle=':', label='Same stories, transformers per-story+EOS (PPL 2.73; card claim: loss 1.004 = PPL 2.73)')
for b, v in zip(bars, ppl):
    ax.text(b.get_x()+b.get_width()/2, v*1.15, f'{v:.2f}' if v<100 else f'{v:,.0f}', ha='center', fontsize=9)
ax.legend(fontsize=7.5, loc='upper left')
ax.set_ylim(1, 20000)
plt.tight_layout()
plt.savefig('fig1-quant-ladder.png', dpi=150)
print("saved")
