import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
labels=['audit folder','note body','final-named','images','archive staging','GPT review','draft md']
vals=[20,24,9,19,3,10,6]
fig,ax=plt.subplots(figsize=(8,4.2))
ax.bar(labels,vals,color='#3a7ca5')
ax.axhline(25,color='gray',ls='--',lw=1)
ax.set_ylim(0,27); ax.set_ylabel('papers (of 25)')
ax.set_title('Paper 026: working-file coverage by type (n=25)')
for i,v in enumerate(vals): ax.text(i,v+0.6,str(v),ha='center')
plt.tight_layout(); plt.savefig('~/workspace/goals/goal/hidden_files/figures-026/fig1-coverage.png',dpi=150)
print('ok')
