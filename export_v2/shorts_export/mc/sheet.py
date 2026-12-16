import sys, glob, os
from PIL import Image, ImageDraw
d=sys.argv[1]; out=sys.argv[2]; cols=int(sys.argv[3]) if len(sys.argv)>3 else 4
fs=sorted(glob.glob(d+'/*.png'), key=lambda f: (len(os.path.basename(f)), os.path.basename(f)))
ims=[Image.open(f).convert('RGB') for f in fs]; w,h=ims[0].size; sc=0.5 if w>300 else 1.0
w2,h2=int(w*sc),int(h*sc); rows=(len(ims)+cols-1)//cols
S=Image.new('RGB',(cols*w2,rows*h2),(30,30,30)); dr=ImageDraw.Draw(S)
for i,(im,f) in enumerate(zip(ims,fs)):
    S.paste(im.resize((w2,h2)),((i%cols)*w2,(i//cols)*h2)); dr.text(((i%cols)*w2+4,(i//cols)*h2+4),os.path.basename(f)[2:-4],fill=(255,255,0))
S.save(out); print(S.size)
