import sys; from PIL import Image, ImageDraw
import os
fs=[int(x) for x in sys.argv[2].split(",")]; W,H=300,533; n=len(fs); c=min(8,n); im=Image.new("RGB",(W*c,H*((n+c-1)//c)))
for i,f in enumerate(fs):
    p=f"/home/claude/shoe/grape_final/f_{f:04d}.jpg"
    if os.path.exists(p): a=Image.open(p).resize((W,H),Image.LANCZOS); ImageDraw.Draw(a).text((5,5),str(f),fill=(255,255,0)); im.paste(a,((i%c)*W,(i//c)*H))
im.save(sys.argv[1],quality=92)
