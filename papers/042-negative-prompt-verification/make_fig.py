import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw
import os
OUT="~/workspace/goals/goal/hidden_files/audit-042"
FIG="~/workspace/goals/goal/hidden_files/figures-042"
ids=["pilot-A1\n(256)","A1","A2","B1","B2"]
times=[254.35,979.94,1030.18,1095.04,1146.24]
plt.figure(figsize=(7,4))
bars=plt.bar(ids,times,color=["#999999","#4477aa","#4477aa","#cc6677","#cc6677"])
plt.ylabel("wall seconds per image")
plt.title("Paper 042: generation time by condition (SD1.5 Q8_0, shared CPU, 20 steps)")
for b,t in zip(bars,times):
    plt.text(b.get_x()+b.get_width()/2,t+25,f"{t:.0f}",ha="center",fontsize=9)
plt.ylim(0,1300)
plt.tight_layout()
plt.savefig(f"{FIG}/fig1-times.png",dpi=150)
# contact sheet of own generated images
imgs=[("A1 neg: (none)","A1.png"),("A2 neg: glasses","A2.png"),("B1 neg: (none)","B1.png"),("B2 neg: rusty","B2.png")]
thumbs=[]
for label,fn in imgs:
    im=Image.open(os.path.join(OUT,fn)).resize((256,256))
    thumbs.append((label,im))
sheet=Image.new("RGB",(512,544),"white")
d=ImageDraw.Draw(sheet)
for i,(label,im) in enumerate(thumbs):
    x=(i%2)*256; y=(i//2)*272
    sheet.paste(im,(x,y+16))
    d.text((x+6,y+3),label,fill="black")
sheet.save(f"{FIG}/fig2-contact-sheet.png")
print("figures done")
