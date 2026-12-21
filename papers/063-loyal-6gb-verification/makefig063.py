import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
# Japanese font if available
import glob
for p in glob.glob('/usr/share/fonts/**/NotoSansCJK*.ttc',recursive=True)+glob.glob('/usr/share/fonts/**/NotoSansJP*.otf',recursive=True):
    font_manager.fontManager.addfont(p)
plt.rcParams['font.family']=['Noto Sans CJK JP','Noto Sans JP','DejaVu Sans']
ctx=[8192,16384,32768,65536,131072,262144]
w=6163839520/2**30
def kv(c,bpe): return 16*4*512*bpe*c/2**30
fig,ax=plt.subplots(figsize=(10,5.6),dpi=160)
for name,bpe,col in [('KV f16（既定）',2,'#c0392b'),('KV q8_0',34/32,'#2471a3'),('KV q4_0',18/32,'#1e8449')]:
    y=[w+kv(c,bpe) for c in ctx]
    ax.plot([c//1024 for c in ctx],y,marker='o',lw=2.4,color=col,label=name)
    ax.annotate(f"{y[-1]:.2f} GiB",(256,y[-1]),textcoords="offset points",xytext=(6,4),fontsize=11,color=col,weight='bold')
for lim,lab in [(8,'8 GiB'),(16,'16 GiB')]:
    ax.axhline(lim,color='gray',ls='--',lw=1); ax.text(8,lim+0.3,lab,color='gray',fontsize=10)
ax.axhline(w,color='black',ls=':',lw=1.2); ax.text(150,w-0.9,f'重みのみ {w:.2f} GiB',fontsize=10)
ax.set_xlabel('文脈長 (Kトークン)'); ax.set_ylabel('重み＋KVキャッシュ (GiB)')
ax.set_title('Loyal 6GB: 262K文脈ではKVキャッシュが重みを追い越す',fontsize=14,weight='bold')
ax.set_xticks([8,16,32,64,128,256]); ax.grid(alpha=.25); ax.legend(frameon=False,loc='upper left')
ax.set_ylim(0,24); ax.set_xlim(0,285)
fig.tight_layout(); fig.savefig('~/workspace/goals/goal/hidden_files/audit-063/fig1-context-memory.png')
print("ok",w,[w+kv(c,2) for c in ctx])
