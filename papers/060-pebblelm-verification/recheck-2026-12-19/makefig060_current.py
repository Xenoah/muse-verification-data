import json,os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
os.chdir(os.path.dirname(os.path.abspath(__file__)))
# japanese font if available
import matplotlib.font_manager as fm
fonts=[f.name for f in fm.fontManager.ttflist if 'Noto' in f.name and 'CJK' in f.name]
if fonts: plt.rcParams['font.family']=fonts[0]
def byop(f):
 d=json.load(open(f)); ops={}
 for x in d:
  e=x['expr']; op='複合' if e=='84 * 3 / 2' else {'+':'加算','-':'減算','*':'乗算','/':'除算'}[[c for c in '+-*/' if c in e][0]]
  ops.setdefault(op,[]).append(x['content_ok'])
 return ops
old=byop('llama-arith-old-fixed-q8.json'); new=byop('llama-arith-q8-current.json')
labels=['加算','減算','乗算','除算','複合']
print({k:(sum(old[k]),sum(new[k]),len(old[k])) for k in labels})
x=range(len(labels)); w=.38
fig,ax=plt.subplots(figsize=(8,4.5))
ax.bar([i-w/2 for i in x],[sum(old[k])/len(old[k])*100 for k in labels],w,label='初版（12/12朝、ラベル修正コピー） 10/20')
ax.bar([i+w/2 for i in x],[sum(new[k])/len(new[k])*100 for k in labels],w,label='現行版（短文リフレッシュ後） 7/20')
for i,k in enumerate(labels):
 ax.text(i-w/2,sum(old[k])/len(old[k])*100+2,f"{sum(old[k])}/{len(old[k])}",ha='center')
 ax.text(i+w/2,sum(new[k])/len(new[k])*100+2,f"{sum(new[k])}/{len(new[k])}",ha='center')
ax.set_xticks(list(x),labels); ax.set_ylim(0,115); ax.set_ylabel('内容正答率 (%)')
ax.set_title('PebbleLM-V1-80M 算術20問（同条件: Q8_0・llama.cpp b12934・貪欲）')
ax.legend(fontsize=9); ax.grid(axis='y',alpha=.3)
fig.tight_layout(); fig.savefig('fig1-arith-old-vs-current.png',dpi=200)
print(fonts[:3])
